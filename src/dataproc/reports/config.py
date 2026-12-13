from dataproc.round3.config import R3_CORE_FIELDS, R3_FIELD_IDS
import os

RAMESH_FIELDS = {"enough-info": "Enough Info",
                    "correct-answer": "Single Correct",
                    "distinct-options": "Unique Options",
                "obviously-wrong": "Good Distractors",
                    "code-correctness": "Correct Code"}

BOOL_PREFIX = "b_"

def bool_field(field):
    return BOOL_PREFIX + field

def original_field(bfield):
    return bfield[len(BOOL_PREFIX):]

BOOL_FIELDS = [bool_field(field) for field in R3_CORE_FIELDS]
#See Ramesh, 2024. Figure 1.
R3_BRIEF_OPTIONS = {"enough-info": ["Yes", "No"],
                  "correct-answer": ["Yes, Marked", "Yes, Unmarked", "No, Multiple", "No, None"],
                  "distinct-options": ["All", "Some", "None"],
                   "obviously-wrong": ["Yes", "No"],
                     "code-correctness": ["Yes", "Minor Issues", "Incomprehensible", "No Code"]
  }


Q_CODES = {key:"Q%d"%(n+1) for n, key in enumerate(R3_FIELD_IDS)}
BOOL_Q_CODES ={bool_field(key):"Q%d"%(n+1) for n, key in enumerate(R3_CORE_FIELDS)}


AUTOEVAL_PATH=os.path.expanduser("~/phd-prj/external/mcq-llm-autoeval/")

#After optimization
AUTOEVAL_D2_SOURCE_DATA = {"Q1": {"path": "data/model_labels/D2/Q1/evaluation.csv",
                        "reference": "criteria 15",
                        "predicted": "auto 15"},
                "Q2": {"path": "data/model_labels/D2/Q2/projection-full.csv",
                    "reference": "criteria 7",
                    "predicted": "prediction"},
                "Q3": {"path": "data/model_labels/D2/Q3/evaluation.csv",
                    "reference": "criteria 12",
                    "predicted": "auto 12"},
                "Q4": {"path": "data/model_labels/D2/Q4/evaluation.csv",
                    "reference": "criteria 14",
                    "predicted": "auto 14"},
                "Q5": {"path": "data/model_labels/D2/Q5/evaluation.csv",
                    "reference": "criteria 16",
                    "predicted": "auto 16"},
                }
