
import os


R3_CORE_FIELDS = ["enough-info","correct-answer","distinct-options",
                   "obviously-wrong", "code-correctness"]


R3_EXTENDED_FIELDS = R3_CORE_FIELDS+  ["appropriateness","clarity"]

R3_NUM_OPTIONS = {"enough-info": 2,
                  "correct-answer": 4,
                  "distinct-options": 3,
                   "obviously-wrong":2,
                     "code-correctness": 4,
                     "appropriateness": 3,
                     "clarity": 3
                     }

R3_LIKERT_FIELDS = ["difficulty","quality"]

R3_FIELD_IDS = R3_EXTENDED_FIELDS + R3_LIKERT_FIELDS

ROUND3_USERS=["user7","user6","user5","user3","user1","user4","user8","user2"]

COORD_USER="user2"

NC_R3_USERS  = ROUND3_USERS.copy()
NC_R3_USERS.remove(COORD_USER)


# Paths
# =====

EXC_PREFIX = "andres/20251210-round3/chain03/"


RESULTS_PATH = os.path.expanduser("~/Documentos/Doctorado/Datos2026/round3/results")

OUT_PATH = os.path.join(os.path.expanduser(RESULTS_PATH), "temp")

# Files
# =====

"""Decisiones por defecto.
Recoge el ejercicio, el campo, los dos valores, y la decisión tomada en segunda revisión, junto a la razón de la decisión.
Son las decisiones tomadas por el investigador en una revisión posterior (previa a las entrevistas).

Fields:
part	ID	exercise	field_id	value1	value2	result	Reason	Other notes	Issue-1	Issue-codes	Solution-level	level	rev-state

Used in `update_solve()`
"""
DEFAULT_RESOLVE = "data/labels/full-resolve-proposals.csv"

"""
All information from interviews.

Fields:
,excluded,exercise,order,type,enough-info,correct-answer,distinct-options,obviously-wrong,code-correctness,appropriateness,clarity,difficulty,quality,Notes,username,Unnamed: 2
0

Created with (concatenates the files from the different intreviews):
```
python -m dataproc.round3.extended generate aggregated out/round3/full-aggregated-interviews.csv
```
"""
AGGREGATED_INT_PATH = "data/labels/full-aggregated-interviews.csv"


"""Output path for solved
"""
SOLVED_PATH_R3 = os.path.join(RESULTS_PATH, "solved-interviews.csv")
DIRECT_MERGE_FIELDS = "out/direct-merge-diff-fields.csv"
