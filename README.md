# mcq-labels-and-analysis
This repository contains a dataset of LLM-generated MCQs, human expert labels and some analysis tools 

# Dataset

The `data/` folder comntains the datasets of this repository.

- `data/mcqs/sample`: contains the sample of MCQs reviewed (inside the folder `andres/20251210-round3/chain03/`, that replicates the folder structure of the sample in LabeLearn platform).
- `data/labels/stacked-reviews-anonym.csv` contains the initial reviews and labels assigned by human experts.
- `data/labels/full-resolve-proposal.csv` contains the resolution of conflicts between raters proposed by the coordinator reviewer.
- `data/labels/full-aggregated-interviews.csv` contains the modified labels that resulted from the interviews with the experts.
- `data/labels/merged/merge-discard.csv` contains the final labels of the dataset, where the MCQs with conflicts that could not be resolved were discarded.

# Other information

Visit our [project website](https://langproc.learninglab.es/) for more information.

Contact: `andrescandido.g at opendeusto dot es`

