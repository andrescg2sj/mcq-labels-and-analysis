

## `stacked-reviews-anonym.csv`

Labels assigned by experts in Phase 2.

Each row contains a review of an MCQ by a single expert.

Columns: 

- exercise: The identifier of the MCQ, defined as a path within the LabeLearn platform.
- enough-info: 'Enough Info' indicator (Q1). 
- correct-answer: 'Single Correct' indicator (Q2). 
- distinct-options: 'Unique Option' indicator (Q3).
- obviously-wrong: 'Good Distractors' indicator (Q4).
- code-correctness: 'Code Correct' indicator (Q5).
- appropriateness: 'Appropriateness' indicator of the rubric (Q6)
- clarity: 'Clarity' indicator of the rubric (Q7).
- difficulty: Difficulty defined as the estimated percent of students that would answer the MCQ correctly (Q8).
- quality: Overall quality of the exercise (Q9).
- comments: Other comments from the reviewer.
- username: The anonymized user identifier of the expert that reviewed ("user1", "user2", etc).


## `full-aggregated-interviews.csv`

This file contains the result of the interviews with human reviewer experts. Among the fileds corresponding to rubric indicators, only those that were updated during the inverview contain data.



- (empty column header): The first column of the table is the row index.
- exercise: MCQ identifier (path in the LabeLearn platform)

- enough-info, ..., quality: Rubric indicators (Q1, ..., Q9).

- Notes: Special remarks noted during the interview.
- username: Anonyimized identifier of the expert interviewed.

## `full-resolve-proposals.csv`

Each row refers to a single field of the review of an MCQ.


- part: Review process parameter. Used internally to identify work packages.
- ID: Review process parameter. Register identfier within each part (part and ID together form a unique row identifier).
- field_id: identifies the field (Values: 'enough-info', 'correct-answer', etc)
- value1: Label value assigned by the first reviewer to the field given by 'field_id'.
- value2: Label value assigned by the second reviewer to the field given by 'field_id'.
- result: Value proposed by the coordinator reviewer.
- Reason: Explanation of the decision in result.
- Other notes: Other relevant information of this review.
- Issue-1: Internal
- Issue-codes: Internal
- Solution-level: Internal
- level: Internal.
- rev-state: Internal
