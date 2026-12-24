"""Feedback schema, descriptive differences and generated-page integration tests."""
import copy
import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path
from performance_lab.feedback import validate_feedback,differences,FEEDBACK_JS,NOTICE
from performance_lab.mentor import render_wellness_page
from performance_lab.wellness import evaluate_wellness,read_wellness
from performance_lab.analytics import analyze,read_days
from performance_lab.report import render_html

ROOT=Path(__file__).resolve().parents[1]


class FeedbackTests(unittest.TestCase):
    def test_synthetic_fixture_and_missing_pairs(self):
        payload=validate_feedback(json.loads((ROOT/"data"/"feedback_demo.json").read_text()))
        self.assertEqual(payload["records"][0]["difference"],{"focus":1,"energy":-1})
        self.assertEqual(payload["records"][1]["difference"],{"focus":None,"energy":None})
        self.assertEqual(payload["records"][1]["status"],"not_completed")

    def test_missing_and_unchanged(self):
        self.assertEqual(differences({"focus":None,"energy":3},{"focus":4,"energy":3}),{"focus":None,"energy":0})

    def test_reject_wrong_differences_and_noninteger_ratings(self):
        payload=json.loads((ROOT/"data"/"feedback_demo.json").read_text())
        wrong=copy.deepcopy(payload)
        wrong["records"][0]["difference"]["focus"]=4
        with self.assertRaisesRegex(ValueError,"difference"):
            validate_feedback(wrong)
        wrong=copy.deepcopy(payload)
        wrong["records"][0]["after"]["focus"]=True
        with self.assertRaisesRegex(ValueError,"ratings"):
            validate_feedback(wrong)

    def test_reject_undeclared_fields_and_origin(self):
        payload=json.loads((ROOT/"data"/"feedback_demo.json").read_text())
        payload["records"][0]["rating_source"]="device_export"
        with self.assertRaisesRegex(ValueError,"self-report"):
            validate_feedback(payload)
        payload["records"][0]["rating_source"]="synthetic_self_report"
        payload["records"][0]["name"]="Unnecessary identity field"
        with self.assertRaisesRegex(ValueError,"exactly"):
            validate_feedback(payload)

    def test_glance_and_collapsed_cycling(self):
        report=analyze(read_days(ROOT/"data"/"demo.csv"))
        report["wellness"]=evaluate_wellness(read_wellness(ROOT/"data"/"wellness_demo.json"))
        html=render_html(report)
        self.assertIn('class="mentor-glance"',html)
        self.assertIn('<details class="period-panel cycling-panel">',html)
        self.assertLess(html.index('Wellness observation graphs'),html.index('Cycling performance'))
        self.assertIn('id="feedback-fields" disabled',html)
        self.assertIn(NOTICE,html)
        self.assertNotIn("localStorage",html)
        self.assertNotIn("sessionStorage",html)
        self.assertNotIn("fetch(",html)
        cycling_only=render_html(analyze(read_days(ROOT/"data"/"demo.csv")))
        self.assertIn('<details class="period-panel cycling-panel" open>',cycling_only)

    @unittest.skipUnless(shutil.which("node"),"Node required for optional emitted script smoke")
    def test_actual_generated_reflection_handler_download_and_clear(self):
        html=render_wellness_page(evaluate_wellness(read_wellness(ROOT/"data"/"wellness_demo.json")))
        script=re.search(r"<script>(.*?)</script>",html,re.S).group(1)
        harness="""
const handlers={};
const element=(id)=>({disabled:id==="feedback-fields"||id==="feedback-export",
 addEventListener:(name,fn)=>handlers[id+":"+name]=fn,reset:()=>{}});
const ids=["mentor-form","feedback-form","feedback-fields","feedback-result","reflection-pending","feedback-export","feedback-clear",
 "mentor-action","mentor-because","mentor-state","mentor-timing"];
const elements=Object.fromEntries(ids.map(id=>[id,element(id)]));
let downloaded="",filename="",revoked=false,payload="";
class Blob {constructor(parts,options){payload=parts.join("");}}
const URL={createObjectURL:()=> "blob:local",revokeObjectURL:()=>{revoked=true;}};
const document={getElementById:id=>elements[id],createElement:()=>({click(){downloaded=payload;filename=this.download;}})};
const setTimeout=fn=>fn();
let values={event:"reading",mood:"",hunger:"1",energy:"4",focus:"1",duration:"240","minutes-until":"15"};
class FormData {get(key){return values[key]??null;}}
const submit=id=>handlers[id+":submit"]({currentTarget:elements[id],preventDefault:()=>{}});
"""
        verify="""
submit("mentor-form");
if(elements["feedback-fields"].disabled)throw Error("reflection did not enable");
values={"after-focus":"4","after-energy":"",status:"completed",choice:"suggestion_used"};
submit("feedback-form");
const display=elements["feedback-result"].textContent;
if(elements["feedback-export"].disabled)throw Error("export not enabled");
handlers["feedback-export:click"]();
const recorded=JSON.parse(downloaded);
handlers["feedback-clear:click"]();
console.log(JSON.stringify({recorded,display,filename,revoked,cleared:elements["feedback-result"].textContent,
 disableExport:elements["feedback-export"].disabled,disableFields:elements["feedback-fields"].disabled}));
"""
        result=json.loads(subprocess.check_output(["node","-e",harness+script+verify],text=True))
        record=validate_feedback(result["recorded"])["records"][0]
        self.assertEqual(record["before"],{"focus":1,"energy":4})
        self.assertEqual(record["after"],{"focus":4,"energy":None})
        self.assertEqual(record["difference"],{"focus":3,"energy":None})
        self.assertIn("no paired change",result["display"])
        self.assertIn("not an effect estimate",result["display"])
        self.assertEqual(record["preparation_choice"],"suggestion_used")
        self.assertEqual(record["rating_source"],"session_self_report")
        self.assertIn("synthetic_device",record["context"]["source_categories"])
        self.assertEqual(result["filename"],"evolution-performance-feedback-v1.json")
        self.assertTrue(result["revoked"])
        self.assertTrue(result["disableExport"])
        self.assertTrue(result["disableFields"])
        self.assertIn("cleared",result["cleared"])


if __name__=="__main__":
    unittest.main()
