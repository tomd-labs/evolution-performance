import copy
import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from performance_lab.wellness import (evaluate_wellness, read_wellness, validate_payload,
                                      preparation, PREPARATION, HUNGER_ACTION,
                                      LOW_ENERGY_ACTION, LOW_FOCUS_ACTION, DEVICE_PAUSE_ACTION, DEVICE_PAUSE_REASON, DEVICE_EXERCISE_ACTION)
from performance_lab.mentor import render_wellness_page, ROUTE_JS
from performance_lab.analytics import read_days, analyze
from performance_lab.report import render_html
from performance_lab.cli import main

ROOT=Path(__file__).resolve().parents[1]


class WellnessTests(unittest.TestCase):
    def setUp(self):
        self.payload=read_wellness(ROOT/"data"/"wellness_demo.json")

    def test_provenance_and_causal_uncertainty(self):
        wellness=evaluate_wellness(self.payload)
        sleep=next(item for item in wellness["possible_factors"] if item["metric"]=="sleep_hours")
        self.assertEqual(sleep["value"],6.4)
        self.assertEqual(sleep["source"],"synthetic_device")
        self.assertEqual(sleep["prior_observations"],7)
        self.assertIn("does not establish a cause",sleep["interpretation"])
        self.assertIn("cannot infer emotions",wellness["uncertainty"])
        self.assertEqual(wellness["preparation"]["action"],HUNGER_ACTION)

    def test_mood_not_inferred_from_device(self):
        payload=copy.deepcopy(self.payload)
        del payload["daily"][-1]["observations"]["mood"]
        wellness=evaluate_wellness(payload)
        self.assertNotIn("mood",wellness["reported_state"])
        self.assertIn("mood",wellness["missing_today"])

    def test_reject_device_inferred_mood(self):
        self.payload["daily"][-1]["observations"]["mood"]["source"]="synthetic_device"
        with self.assertRaisesRegex(ValueError,"explicitly self-reported"):
            validate_payload(self.payload)

    def test_change_in_source_not_compared(self):
        self.payload["daily"][-1]["observations"]["sleep_hours"]["source"]="manual_entry"
        result=evaluate_wellness(self.payload)
        sleep=next(item for item in result["possible_factors"] if item["metric"]=="sleep_hours")
        self.assertNotIn("prior_7day_median",sleep)

    def test_missing_day_does_not_reuse_past_ratings(self):
        self.payload["as_of"]="2026-11-10"
        result=evaluate_wellness(self.payload)
        self.assertEqual(result["reported_state"],{})
        self.assertEqual(result["possible_factors"],[])
        self.assertEqual(result["preparation"]["action"],PREPARATION["meeting"])

    def test_event_and_state_priority(self):
        cases=[("meeting",{"hunger":4},HUNGER_ACTION),("reading",{"focus":1},LOW_FOCUS_ACTION),
               ("social",{"energy":1},LOW_ENERGY_ACTION),("meal",{"hunger":4},PREPARATION["meal"]),
               ("exercise",{},PREPARATION["exercise"])]
        for event,state,expected in cases:
            with self.subTest(event=event):
                self.assertEqual(preparation(event,state)["action"],expected)

    def test_device_context_prompts_pause_only_for_appropriate_activity(self):
        payload=copy.deepcopy(self.payload)
        obs=payload["daily"][-1]["observations"]
        obs["hunger"]["value"]=2
        obs["energy"]["value"]=3
        obs["focus"]["value"]=3
        data=evaluate_wellness(payload)
        self.assertIn("stress_score",data["higher_device_observations"])
        self.assertEqual(data["preparation"]["action"],DEVICE_PAUSE_ACTION)
        self.assertEqual(data["preparation"]["because"],DEVICE_PAUSE_REASON)
        self.assertEqual(preparation("exercise",{},True)["action"],DEVICE_EXERCISE_ACTION)
        self.assertEqual(preparation("social",{"hunger":5},True)["action"],HUNGER_ACTION)

    def test_current_device_value_without_history_not_flagged(self):
        self.payload["daily"]=self.payload["daily"][-1:]
        result=evaluate_wellness(self.payload)
        self.assertEqual(result["higher_device_observations"],[])

    def test_duration_and_preparation_window_are_explicit_inputs(self):
        self.assertEqual(evaluate_wellness(self.payload)["upcoming"]["duration_minutes"],45)
        self.payload["upcoming"]["minutes_until"]=-1
        with self.assertRaisesRegex(ValueError,"minutes_until"):
            validate_payload(self.payload)

    def test_validation_nonfinite_duplicate_future_and_unknown_event(self):
        for change in ("nan","duplicate","future","unknown"):
            p=copy.deepcopy(self.payload)
            if change=="nan": p["daily"][-1]["observations"]["sleep_hours"]["value"]=float("nan")
            if change=="duplicate": p["daily"].append(p["daily"][-1])
            if change=="future": p["daily"][-1]["date"]="2099-01-01"
            if change=="unknown": p["upcoming"]["kind"]="work"
            with self.subTest(change=change):
                with self.assertRaises(ValueError): validate_payload(p)

    def test_html_standalone_and_combined(self):
        wellness=evaluate_wellness(self.payload)
        doc=render_wellness_page(wellness)
        for field in ("Built for your next moment.","Performance Mentor","<form id=\"mentor-form\"",
                      "synthetic_device","synthetic_self_report","No missing values are filled"):
            self.assertIn(field,doc)
        combined=analyze(read_days(ROOT/"data"/"demo.csv"))
        combined["wellness"]=wellness
        html=render_html(combined)
        self.assertIn("Cycling performance",html)
        self.assertIn("Weekly calendar analytics",html)
        self.assertIn("mentor-form",html)

    def test_cli_json_wellness_only_and_html_combined(self):
        with TemporaryDirectory() as directory:
            dest=Path(directory)
            well=str(ROOT/"data"/"wellness_demo.json")
            target=dest/"wellness.json"
            self.assertEqual(main(["--wellness",well,"-o",str(target)]),0)
            self.assertEqual(json.loads(target.read_text())["wellness"]["upcoming"]["kind"],"meeting")
            target=dest/"combined.html"
            self.assertEqual(main([str(ROOT/"data"/"demo.csv"),"--wellness",well,"--format","html","-o",str(target)]),0)
            self.assertIn("mentor-form",target.read_text())

    @unittest.skipUnless(shutil.which("node"),"Node not available for optional DOM wiring smoke test")
    def test_generated_form_wires_session_updates(self):
        html=render_wellness_page(evaluate_wellness(self.payload))
        script=re.search(r"<script>(.*?)</script>",html,re.S).group(1)
        # Minimal DOM/form harness invokes the exact handler emitted in the report.
        harness="""
let callback=null;
const form={addEventListener:(event,fn)=>{ if(event!=="submit")throw Error("wrong event"); callback=fn; }};
const button={addEventListener:()=>{}};
const elements={"mentor-form":form,"mentor-action":{},"mentor-because":{},"mentor-timing":{},"mentor-state":{},
  "feedback-form":{addEventListener:()=>{},reset:()=>{}},"feedback-fields":{},"feedback-result":{},
  "reflection-pending":{},"feedback-export":button,"feedback-clear":button};
const document={getElementById:(id)=>elements[id]};
class FormData { get(key){ return ({event:"reading",mood:"",hunger:"1",energy:"4",focus:"1",duration:"240","minutes-until":"15"})[key]; } }
"""
        verify="""
if(!callback)throw Error("handler not attached");
let cancelled=false;callback({currentTarget:form,preventDefault:()=>{cancelled=true}});
if(!cancelled)throw Error("form did not prevent submission");
console.log(JSON.stringify([elements["mentor-action"].textContent,elements["mentor-because"].textContent,elements["mentor-state"].textContent,elements["mentor-timing"].textContent]));
"""
        action,because,state,timing=json.loads(subprocess.check_output(["node","-e",harness+script+verify],text=True))
        self.assertEqual(action,LOW_FOCUS_ACTION)
        self.assertIn("Focus was rated",because)
        self.assertIn("reading",state)
        self.assertIn("Self-reported; not saved",state)
        self.assertIn("240 min",timing)
        self.assertIn("15 min",timing)

    @unittest.skipUnless(shutil.which("node"),"Node not available for optional browser logic parity")
    def test_javascript_route_matches_python_cases(self):
        config={"events":PREPARATION,"hunger":HUNGER_ACTION,"lowEnergy":LOW_ENERGY_ACTION,"lowFocus":LOW_FOCUS_ACTION}
        cases=[]
        for event in PREPARATION:
            for state in ({},{"hunger":4},{"energy":1},{"focus":2},{"hunger":3,"energy":4,"mood":1}):
                cases.append([event,state])
        script=ROUTE_JS+"\nconst c="+json.dumps(config)+";const cases="+json.dumps(cases)+";console.log(JSON.stringify(cases.map(([event,state])=>nextPreparation(event,state,c))));"
        result=json.loads(subprocess.check_output(["node","-e",script],text=True))
        for (event,state),(action,because) in zip(cases,result):
            self.assertEqual({"action":action,"because":because},preparation(event,state))
        config.update(higherDevice=True,devicePause=DEVICE_PAUSE_ACTION,deviceReason=DEVICE_PAUSE_REASON,deviceExercise=DEVICE_EXERCISE_ACTION)
        script=ROUTE_JS+"\nconst c="+json.dumps(config)+";const cases="+json.dumps(cases)+";console.log(JSON.stringify(cases.map(([event,state])=>nextPreparation(event,state,c))));"
        result=json.loads(subprocess.check_output(["node","-e",script],text=True))
        for (event,state),(action,because) in zip(cases,result):
            self.assertEqual({"action":action,"because":because},preparation(event,state,True))


if __name__=="__main__":
    unittest.main()
