# Who Directs the Agent?

Code and data for the CS 399 paper *Who Directs the Agent? The Division of Responsibility Between Developers and Coding Agents in Agent Skills and Specifications* by Paris Asante and Mouhamed Traore (The College of Wooster, Fall 2026).

We study who writes the instruction files that direct AI coding agents (agent skills and spec-driven development specs) and how much freedom those files leave to the agent.

- **RQ1 (Authorship):** Who creates and maintains agent skills and specs, humans or coding agents?
- **RQ2 (Autonomy):** How much autonomy do skill instructions grant coding agents, and do skills created later differ from earlier ones?

## Data

We use the official samples of two public datasets. They are not copied into this repository; download them from their sources.

| Dataset | Sample we used | Full dataset |
|---|---|---|
| GitSkills (Destefanis et al., MSR 2027) | https://github.com/giuseppedestefanis/gitskills-sample | https://huggingface.co/datasets/mvaccargiu/gitskills |
| SpecMine (Agarwal et al., MSR 2027) | https://github.com/shyamagarwal13/specmine-official | https://doi.org/10.5281/zenodo.22102779 |

```bash
mkdir data && cd data
git clone https://github.com/giuseppedestefanis/gitskills-sample
unzip gitskills-sample/agent_skills_sample.zip -d gitskills
git clone https://github.com/shyamagarwal13/specmine-official
cd ..
```

## Running the analysis

```bash
pip install -r requirements.txt
mkdir work && cd work
python ../scripts/rq1.py ../data/gitskills/agent_skills_sample.db ../data/specmine-official ../scripts   # RQ1 labels -> rq1.json
python ../scripts/rq2.py ../data/gitskills/agent_skills_sample.db                                         # RQ2 specificity -> rq2.json
python ../scripts/agents.py ../data/gitskills/agent_skills_sample.db ../data/specmine-official ../scripts # agent tools and signals
python ../scripts/figs.py                                                                                 # paper figures
```

Run `rq1.py` before `rq2.py`, because RQ2 uses the RQ1 labels.

| Script | What it does |
|---|---|
| `scripts/common.py` | The labeling rules: a commit is `agent`, `bot` or `human` |
| `scripts/rq1.py` | Labels every skill and spec commit and computes authorship shares |
| `scripts/rq2.py` | Counts file paths, commands, numbered steps and constraint words per skill and runs the tests |
| `scripts/agents.py` | Which agent tools and which signals the agent labels come from |
| `scripts/figs.py` | Draws the two result figures |

`results/` holds the outputs we report in the paper (`rq1.json`, `rq2.json`).

## Label validation

`validation/` holds the stratified sample of 200 commits used to check the labels:

- `make_sample.py`: draws the sample from the two datasets (fixed seed 399) and writes the labeling sheet with each commit's message and author
- `manual_labels.csv`: the manual label for each of the 200 commits, by sample id
- `script_labels_KEY_do_not_open_before_labeling.csv`: the automatic label for each commit, by sample id
- `compute_kappa.py`: Cohen's kappa, precision and recall

## Figures

`figures/` holds the method overview and the two result figures used in the paper.
