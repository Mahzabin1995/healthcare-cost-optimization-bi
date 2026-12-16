import json
import tempfile
import unittest
from pathlib import Path
import numpy as np
import pandas as pd
from health_finance import data,forecast,optimization,scenario,evidence
from health_finance.run import run


class DataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables=data.generate(42,2,36)
    def test_deterministic(self):
        a=data.generate(42,2,36)
        for k in a:pd.testing.assert_frame_equal(a[k],self.tables[k])
    def test_key_reconciliation(self):
        p=data.consolidate(self.tables)
        self.assertEqual(len(p),288)
        np.testing.assert_allclose(p.total_cost,p[data.COSTS].sum(axis=1))
        self.assertTrue((p.occupied_bed_days<=p.bed_day_capacity).all())
    def test_duplicate(self):
        t={k:v.copy() for k,v in self.tables.items()}
        t["flow"]=pd.concat([t["flow"],t["flow"].iloc[:1]])
        with self.assertRaises(ValueError):data.consolidate(t)
    def test_unmatched(self):
        t={k:v.copy() for k,v in self.tables.items()}
        t["flow"]=t["flow"].iloc[1:]
        with self.assertRaises(ValueError):data.consolidate(t)
    def test_invalid_value(self):
        t={k:v.copy() for k,v in self.tables.items()}
        t["staffing"].loc[0,"overtime_hours"]=-1
        with self.assertRaises(ValueError):data.consolidate(t)
    def test_balance(self):
        t={k:v.copy() for k,v in self.tables.items()}
        t["flow"].loc[0,"overflow_bed_days"]+=10
        with self.assertRaises(ValueError):data.consolidate(t)
    def test_kpis(self):
        p=data.consolidate(self.tables)
        r=data.kpis(p)
        self.assertAlmostEqual(r["cost_per_case"],p.total_cost.sum()/p.cases.sum())
        self.assertLessEqual(r["bed_utilization"],1)
    def test_bad_config(self):
        with self.assertRaises(ValueError):data.generate(42,1,36)
        with self.assertRaises(ValueError):data.generate(42,2,12)


class ForecastTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.panel=data.consolidate(data.generate(42,2,36))
        cls.frame=forecast.windows(cls.panel)
    def test_future_mutation(self):
        first=self.frame.iloc[0]
        panel=self.panel.copy()
        mask=(panel.hospital==first.hospital)&(panel.department==first.department)&(panel.month==first.target_month)
        panel.loc[mask,"total_cost"]+=100
        panel.loc[mask,"cases"]+=10
        changed=forecast.windows(panel).iloc[0]
        np.testing.assert_allclose(first[forecast.NUM].astype(float),changed[forecast.NUM].astype(float))
        self.assertAlmostEqual(changed.target_cost-first.target_cost,100)
        self.assertEqual(changed.target_cases-first.target_cases,10)
    def test_seasonal_baseline(self):
        f=self.frame.iloc[0]
        row=self.panel[(self.panel.hospital==f.hospital)&(self.panel.department==f.department)&(self.panel.month==f.target_month-12)].iloc[0]
        self.assertEqual(f.cost_year_ago,row.total_cost)
    def test_split(self):
        p=forecast.split(self.frame,36)
        self.assertLess(p["train"].target_month.max(),p["validation"].target_month.min())
        self.assertLess(p["validation"].target_month.max(),p["test"].target_month.min())
        self.assertEqual(sum(len(v) for v in p.values()),len(self.frame))
    def test_metrics(self):
        r=forecast.metrics([1.,3.],[1.,3.])
        self.assertEqual((r["mae"],r["wape_pct"]),(0.,0.))
        self.assertIsNone(forecast.metrics([0],[1])["wape_pct"])
        with self.assertRaises(ValueError):forecast.metrics([1],[float("nan")])
    def test_gap(self):
        p=self.panel.drop(index=3)
        with self.assertRaises(ValueError):forecast.windows(p)
    def test_evaluation(self):
        r,p=forecast.evaluate(self.frame,36)
        self.assertEqual(set(r["targets"]),{"cost","cases"})
        for label,res in r["targets"].items():
            chosen=res["selected_by_validation_mae"]
            self.assertEqual(res["metrics"]["validation"][chosen]["mae"],min(x["mae"] for x in res["metrics"]["validation"].values()))
        self.assertTrue((p.prediction>=0).all())


class OptimizationTests(unittest.TestCase):
    def test_capacity(self):
        p=optimization.allocate_capacity([5,3],[5,3],[5,3],[5,3],5,1,2,3,[1,1])
        self.assertEqual(p["regular_used"],5);self.assertEqual(p["total_cost"],11)
        for row in p["plan"]:
            self.assertEqual(row["regular"]+row["supplemental"]+row["external"],row["required"])
        self.assertEqual(p["unmet_units"],0)
    def test_infeasible(self):
        with self.assertRaises(ValueError):optimization.allocate_capacity([5],[1],[1],[1],1,1,2,3)
    def test_invalid(self):
        with self.assertRaises(ValueError):optimization.allocate_capacity([5],[1],[1],[1],1,3,2,1)
    def test_procurement(self):
        s=[{"name":"A","pack":5,"max_packs":5,"price_per_pack":10,"fixed_fee":2,"eligible":True},
           {"name":"B","pack":5,"max_packs":10,"price_per_pack":1,"fixed_fee":0,"eligible":False}]
        r=optimization.procurement(9,1,s,1)
        self.assertEqual(r["bought_units"],10);self.assertEqual(r["ending_stock"],2)
        self.assertEqual(r["orders"][1]["packs"],0)
        self.assertEqual(r["total_cost"],24)
    def test_procurement_infeasible(self):
        s=[{"name":"A","pack":1,"max_packs":1,"price_per_pack":1,"fixed_fee":0,"eligible":True}]
        with self.assertRaises(ValueError):optimization.procurement(9,1,s)
    def test_full_scenarios(self):
        r=optimization.scenarios([100.,200.,80.,150.])
        for k in ("workforce","flow_capacity"):
            self.assertLessEqual(r[k]["total_cost"],r[k]["illustrative_feasible_comparison_cost"])
            self.assertEqual(r[k]["unmet_units"],0)
        self.assertEqual(r["procurement"]["unmet_units"],0)


class EvidenceAndScenarioTests(unittest.TestCase):
    def test_evidence(self):
        rows=evidence.read_claims()
        self.assertEqual(len(rows),17)
        self.assertEqual(rows[0]["low"],450000)
        self.assertTrue(all(r["status"]=="paper_reported_not_revalidated" for r in rows))
    def test_bad_evidence(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"bad.csv";p.write_text("claim_id,measure\nx,example\n")
            with self.assertRaises(ValueError):evidence.read_claims(p)
    def test_scenario(self):
        r=scenario.cost_benefit({"a":100},{"a":.2},15,5,2)
        self.assertEqual(r["annual_net"],15)
        self.assertEqual(r["simple_payback_years"],1)
        self.assertEqual(r["undiscounted_net"],15)
    def test_scenario_negative(self):
        r=scenario.cost_benefit({"a":100},{"a":.01},15,5,2)
        self.assertIsNone(r["simple_payback_years"])
        with self.assertRaises(ValueError):scenario.cost_benefit({"a":100},{"a":1.1},15,5,2)


class IntegrationTests(unittest.TestCase):
    def test_full_run(self):
        with tempfile.TemporaryDirectory() as t:
            out=Path(t)/"run"
            r=run(out,{"seed":42,"hospitals":2,"months":36})
            self.assertEqual(r["panel_rows"],288)
            self.assertTrue(r["status"].startswith("synthetic"))
            for item in ["report.json","bi_monthly_panel.csv","bi_monthly_kpis.csv","forecast_predictions.csv","allocation_plan.csv",
                         "paper_claims_separate.csv","cost_trends.png","cost_forecast.png","forecast_comparison.png","optimization_scenarios.png"]:
                self.assertGreater((out/item).stat().st_size,0)
            self.assertEqual(json.loads((out/"report.json").read_text())["paper_evidence"]["rows"],17)
            with self.assertRaises(FileExistsError):run(out,{"seed":42,"hospitals":2,"months":36})


if __name__=="__main__":
    unittest.main()
