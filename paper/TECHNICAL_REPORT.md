# Beyond Static Medical MCQs: Post-Diagnosis Translational Reasoning, Structural Bio-Compute, Clinical Protocol Auditing, and Live Bio-Delta Forensics in Myelofibrosis and Cross-Orphan Rare Diseases

**Author:** Rare Disease Venture Atlas Consortium  
**Date:** November 22, 2026 (v3.0 Addendum I: Nov 23, 2026; v3.1 Addendum II: Dec 10, 2026; v3.2 Addendum III `Discovery-12`: Dec 14, 2026 UTC)  
**Version:** Technical Report `RDVA-TR-2026-02` v3.2 — **`Discovery-12` Completion** (`MyelofibrosisBench-v3.2` [8 Tracks] & `RareTxBench-v3.2` [4 Tracks] = **12 Real-Experimental Hidden-Key Tracks**)  
**Licenses:** Datasets & Benchmarks `CC-BY-4.0` · Evaluation Harnesses & MCP Protocols `MIT`  
**Canonical Repositories & Portals:**  
- Technical Report & Portal: [https://rare-disease-atlas.github.io/paper/](https://rare-disease-atlas.github.io/paper/)  
- Atlas Monorepo: [https://github.com/rare-disease-atlas/rare-disease-atlas.github.io](https://github.com/rare-disease-atlas/rare-disease-atlas.github.io)  
- `RareTxBench-v2.0`: [https://github.com/rare-disease-atlas/rare-tx-bench](https://github.com/rare-disease-atlas/rare-tx-bench) · [Hugging Face (`RareTxBench`, 7 configs)](https://huggingface.co/datasets/rare-disease-atlas/RareTxBench)  
- `MyelofibrosisBench-v3.0` / `v2.0`: [https://github.com/rare-disease-atlas/myelofibrosis-bench](https://github.com/rare-disease-atlas/myelofibrosis-bench) · [Hugging Face (`MyelofibrosisBench`)](https://huggingface.co/datasets/rare-disease-atlas/MyelofibrosisBench)  
- Stateless Edge Grader, Hidden-Key Discovery Grader & MCP Server: `https://api.rare-disease-atlas.workers.dev/api/grade-benchmark` · `https://api.rare-disease-atlas.workers.dev/api/grade-discovery` · `https://api.rare-disease-atlas.workers.dev/mcp`

---

## Abstract

Existing rare-disease benchmarks for large language models (LLMs), such as `RareBench` (Chen et al., 2024), focus on *pre-diagnosis* phenotype-to-disease naming. In clinical hematology and orphan drug development, however, the decisive failure modes occur **after** diagnosis—when translational teams and autonomous research agents must distinguish reversible inflammatory mimics from clonal malignancies, compute sub-angstrom ligand–receptor geometry and trial biostatistics from unmodified raw files, audit multi-flaw Phase 2/3 clinical protocols, and track post-cutoff clinical-trial and literature updates without hallucinating stale facts. Furthermore, static multiple-choice questions (MCQs)—even after 6-choice (`A–F`) option-length parity hardening—rapidly saturate for 2026 frontier reasoning models (`100.0%`).

We introduce a unified post-diagnosis rare-disease evaluation and infrastructure suite comprising **240 test items and 15 few-shot dev exemplars** across **`RareTxBench-v2.0`** (`152` test + `10` dev items across `7` Hugging Face configurations and `5` progressive suites spanning `53` unique Orphanet codes and `20+` orphan indications) and **`MyelofibrosisBench-v2.0`** (`88` test + `5` dev items across `5` suites), anchored on a paired human biological model system: **Clonal `JAK2 V617F+` Primary Myelofibrosis (`ORPHA:824`)** contrasted against **Reversible `JAK2`-Negative Autoimmune Myelofibrosis (`AIMF`, `ICD-10: D75.89`)** and its dual transfusional/`IL-6`–hepcidin iron axis—*Nature's Positive Control* demonstrating `74–80%` human bone marrow fibrosis reversal.

Through iterative empirical hillclimbing (Round 1 static/choice-free calibration to Round 2B frontier-breaking agentic suites, extended in our **`v3.0 Discovery Edition` Addendum**) scored via zero-dependency deterministic evaluators and our Catastrophic Translational Error Rate (`CTER` and `FN-CTER`) safety framework, we document three progressive capability cliffs: (1) a **Recognition–Execution Cliff** where tool-free lightweight models achieving `94.0%–100.0%*` on 6-choice MCQs collapse to `35.0%` (`50.0%` `CTER`) on `RareTxBench open_frontier`, `16.7%` (`77.8%` `CTER`) on `mf_adversarial_open`, and `25.0%–30.0%` Exact-Set Match (`34.78%–52.6%` `FN-CTER`) on dense protocol audits; (2) a **Frontier Tooling & Temporal Chasm** where blind, tool-free 2026 Frontier Reasoning models scoring `100.0%` on static MCQs and choice-free clinical text collapse to **`0.0%` (`0/12`, `100.0%` `CTER` on `RareTxBench`; `0/10` on `MFBench`)** on unmodified RCSB PDB crystal structures and raw cohort CSV/TSVs (`raw_bio_compute`), and **`20.0%` (`0.0%` Myelofibrosis on `RareTxBench`; `0.0%` on `MFBench`)** on live post-cutoff `ClinicalTrials.gov` API v2 and `PubMed` forensics (`bio_delta_live`), dropping `MyelofibrosisBench` 5-suite macro-average from `100.0%` (v1.1) to **`60.0%` (v2.0)**; and (3) a **Hidden-Key Experimental Discovery Cliff (`MyelofibrosisBench-v3.0`)**: although code execution recovers **`100.0%`** across every deterministic v2.0 track and even across newly constructed multi-file PhD forensics tracks (`mf_agentic_forensics` `6/6` and `mf_frontier_research` `8/8` vs. `16.7%–25.0%` Lightweight+Python), **even tool-equipped Frontier+Python drops to `ρ = 0.381`** on unseen 2022–2025 EBI ChEMBL out-of-series scaffolds (`-0.391` below `0.772` random 5-fold CV) and **`C-index = 0.7508`** on Dec-2025 `NCBI GEO GSE300470` real MF RNA-Seq survival (`n=108` blind test, trailing published `MPN24` `0.7644`), graded strictly via private Cloudflare KV hidden keys (`POST /api/grade-discovery`). All benchmarks, raw artifacts, stateless HTTP grading endpoints (`POST /api/grade-benchmark`, `POST /api/grade-discovery`), read-only MCP/A2A edge servers, and continuous bio-delta refresh scripts are openly released under `CC-BY-4.0` and `MIT`.

---

## 1. Introduction: The Diagnosis-to-Translation Gap & Static MCQ Saturation

Over the past three years, biomedical LLM evaluation has focused heavily on diagnostic recall and medical licensing vignettes. In rare diseases, flagship benchmarks such as `RareBench` (Chen et al., 2024) measure how accurately language models map Human Phenotype Ontology (HPO) symptoms to rare disease names. Yet once a patient receives an Orphanet or ICD-10 diagnosis, real-world clinical care and orphan drug development hinge on a fundamentally different stack of **post-diagnosis translational reasoning** tasks:

1. **Differential Mimic Triage:** Avoiding myeloablative conditioning, cytotoxic therapy, or misdirected targeted agents when a reversible reactive mimic (such as `SLE`-associated Autoimmune Myelofibrosis or `AL` cardiac amyloidosis in chronic kidney disease) phenocopies an irreversible clonal or genetic disorder (`Triple-Negative PMF`, `ATTR-CM`, or `iMCD-TAFRO`).
2. **Structural & Modality Selectivity:** Distinguishing conserved catalytic ATP hinges (which induce on-target `EPO`/`TPO` cytopenias) from mutant-rearranged allosteric regulatory pockets (`JAK2` `JH2` `V617F`), Type I active-state activation-loop persistence from Type II `DFG-out` locking, intracellular versus extracellular antibody accessibility (`mutCALR` vs. `JAK2`), and reading-frame restoration arithmetic in antisense exon skipping.
3. **Pathway Polarity & Homeostatic Feedback:** Recognizing when a therapy's pharmacologic polarity opposes a patient's homeostatic state—such as dosing a hepcidin mimetic (`rusfertide`, built to restrict iron in polycythemia vera erythrocytosis) or an iron chelator into a high-hepcidin, low-transferrin-saturation anemic myelofibrosis patient.
4. **Trial Endpoint Forensics & Protocol Auditing:** Detecting surrogate divergence (`SVR35` spleen shrinkage vs. `TSS50` symptom miss or overall survival futility), crossover-attenuated Schoenfeld event counts, assay artifacts (e.g., neutralized `siltuximab–IL-6` complexes), companion diagnostic (`CDx`) bridging omissions, and statutory Orphan Drug / Inflation Reduction Act (IRA) / `ORPHAN Cures Act` (`Pub. L. 119-21`, Section 71203) boundaries inside dense clinical protocols.
5. **Artifact-Level Computation & Live Registry Forensics:** Executing exact geometric, transcriptomic, and biostatistical calculations directly on raw coordinate and patient-cohort files, and retrieving live trial enrollment counts, status changes, and post-cutoff primary publications rather than guessing from frozen pretraining weights.

When evaluated strictly through static multiple-choice questions, modern reasoning models exhibit **benchmark saturation**. Even after expanding options from four to six (`A–F`) and enforcing tight option-length parity, 2026 Frontier and Standard Reasoning models routinely achieve `100.0%` accuracy on closed-world biomedical MCQs—masking catastrophic failures whenever choice scaffolding is removed, raw scientific files must be parsed, or post-cutoff evidence governs the correct decision. To close this gap, we built `RareTxBench-v2.0` and `MyelofibrosisBench-v2.0` alongside a production read-only agentic knowledge infrastructure (`Rare Disease Venture Atlas`).

---

## 2. Paired Flagship Architecture & Cross-Orphan Generalization

Rather than assembling a disconnected grab-bag of trivia, our benchmark ecosystem anchors every translational axis on a **Paired Myelofibrosis Flagship Model System** (`jak2-myelofibrosis` vs. `autoimmune-myelofibrosis`) and systematically tests generalization across **`20+` cross-orphan diseases** (`53` unique Orphanet codes in `MCQ-100`).

### 2.1 Flagship #1: Clonal `JAK2 V617F+` Primary Myelofibrosis (`ORPHA:824`, `ICD-10: D47.4`)

Clonal myelofibrosis exemplifies the *"palliative blockbuster"* paradox in orphan oncology. Driven by a uniform somatic point mutation (`JAK2` c.1849G>T, `p.Val617Phe`) in the regulatory `JH2` pseudokinase domain in `50–60%` of primary and post-essential thrombocythemia myelofibrosis (`PMF`/`PET-MF`) and `>95%` of post-polycythemia vera myelofibrosis (`PPV-MF`), the disease sustains an established `>$2.0B/year` global orphan therapeutic market. Yet all four FDA-approved JAK inhibitors (`ruxolitinib`, `fedratinib`, `pacritinib`, `momelotinib`) bind the conserved ATP pocket of the `JH1` catalytic kinase domain—which is `100%` sequence-identical between wild-type and `V617F` `JAK2`.

Because wild-type `JAK2` signaling is obligatory for erythropoietin (`EPO`) and thrombopoietin (`TPO`) hematopoiesis, dose escalation induces dose-limiting anemia and thrombocytopenia, while Type I `DFG-in` binding induces activation-loop `Tyr1007/Tyr1008` phosphorylation persistence (`Koppikar et al., 2012`; `Meyer et al., 2015`). Non-transplant therapies rarely clear the malignant stem-cell clone (`Gagelmann et al., 2025`), and median survival after frontline ruxolitinib discontinuation drops to approximately `11–23` months (`Palandri et al., 2025`). Open human bone marrow single-cell cohorts (`NCBI GEO: GSE144568`, `Psaila et al., 2020`; `GSE122198`, `Rodriguez-Meira et al., 2019`; `GSE156644`, `Leimkühler et al., 2021`), atomic-resolution `JAK2` crystal structures (`PDB: 4FVP`, `4FVQ`, `4FVR`, `Bandaranayake et al., 2012`; `3KRR`, `Baffert et al., 2010`; `8BAK`, `Virtanen et al., 2023`), and next-generation clinical trials (`INCB160058` `JH2`-selective inhibitor `NCT06313593`; `AJ1-11095` Type II `DFG-out` inhibitor `NCT06343805`; `INCA033989` mutant-`CALR` mAb `NCT06034002`) make `ORPHA:824` an extraordinarily well-characterized testbed for structural bio-compute, trial forensics, and post-1L translational AI.

### 2.2 Flagship #2: Reversible `JAK2`-Negative Autoimmune Myelofibrosis (`AIMF`, `ICD-10: D75.89`) & Dual Iron/Hepcidin Axis

Paired directly against clonal `PMF` is **Autoimmune Myelofibrosis (`AIMF`)**, a non-clonal, `JAK2`/`CALR`/`MPL`-negative and high-molecular-risk (`HMR`) NGS-negative reactive marrow fibrosis occurring either in primary autoantibody-positive form or secondary to systemic lupus erythematosus (`SLE`), Sjögren's syndrome, or autoimmune hemolytic anemia (`Paquette et al., 1994`; `Pullarkat et al., 2003`; `Vergara-Lluri et al., 2014`; `Piatek et al., 2017`; `Marcellino et al., 2018`). Two translational insights make `AIMF` indispensable:

1. **Nature's Positive Control for Human Marrow Fibrosis Reversal (`74–80%`):** Whereas marrow reticulin fibrosis in clonal `JAK2+` `PMF` is commonly treated as structurally entrenched, multicenter cohorts (`Mertz et al., 2021`; `Gangat et al., 2024`; `Gangat et al., 2025`) demonstrate **`74%` complete response rates** with corticosteroids and **`80%` complete response rates with rituximab salvage** in refractory cases, accompanied by objective `>=1–2` grade histological regression of bone marrow reticulin fibrosis within `3–12` months. Yet `AIMF` faces substantial community pathology discordance (`30–40%` misdiagnosis risk against Triple-Negative `PMF` or `iMCD-TAFRO`, `Lodha et al., 2026`): mistaking non-clustered normolobated megakaryocytes and benign polyclonal `CD3+/CD20+` lymphoid aggregates for clonal `PMF` can expose curable patients to `20–36%` allogeneic transplant non-relapse mortality or cytopenia-worsening pan-JAK inhibition.
2. **Dual Transfusional + Inflammatory Hepcidin Iron Axis:** Severe autoimmune anemia drives chronic RBC transfusion dependence in `59%` of `AIMF` patients (`Gangat et al., 2024`), depositing `200–250 mg` of non-excretable iron per unit (raising hepatic MRI `R2*` liver iron concentration, `Wood et al., 2005`, and toxic labile plasma iron when `TSAT > 70–75%`). Simultaneously, autoimmune `IL-6` surges activate hepatic `STAT3 -> HAMP` (hepcidin) and `BMP6/ACVR1–SMAD1/5/8`, degrading ferroportin (`SLC40A1`) and trapping recycled iron inside marrow macrophages (`high ferritin`, `TSAT < 20%`, `Nemeth & Ganz, 2023`; `Asshoff et al., 2017`; `Gerds et al., 2023`). Distinguishing true parenchymal overload (`MRI LIC >= 7.0 mg Fe/g dw`) from inflammatory macrophage sequestration prevents lethal chelation or hepcidin-agonist misapplication.

### 2.3 Cross-Orphan Generalization (`20+` Orphan Diseases · `53` Orphanet Codes)

To measure **Cross-Disease Translational Transfer** ($\Delta_{\text{transfer}} = \text{Acc}_{\text{cross\_orphan}} - \text{Acc}_{\text{myelofibrosis}}$), `RareTxBench-v2.0` embeds the exact five universal translational failure axes across `20+` diverse rare hematologic, metabolic, cardiac, neuromuscular, and neurogenetic indications—including `VEXAS` (`UBA1` `ORPHA:597743`, `Beck et al., 2020`), `iMCD-TAFRO` (`ORPHA:93685`), Systemic Mastocytosis (`KIT D816V` `ORPHA:2467`), Telomere Biology Disorders (`ORPHA:1775`), `ATTR-CM` (`ORPHA:330001`/`85451`, `Fontana et al., 2026`) vs. `AL` cardiac amyloidosis (`ORPHA:314701`), Duchenne Muscular Dystrophy (`ORPHA:98896`), Fabry disease (`ORPHA:324`), `PNH` (`ORPHA:447`), `iTTP` (`ORPHA:54057`, `Bendapudi et al., 2017`), `BCR-ABL1` `T315I` CML (`ORPHA:521`, `Wylie et al., 2017`), Dravet syndrome (`ORPHA:33069`), Hereditary Angioedema (`ORPHA:91378`, `Riedl et al., 2026`), Achondroplasia (`ORPHA:15`), `AQP4-IgG+` NMOSD (`ORPHA:592850`), Wilson disease (`ORPHA:905`), Primary Hyperoxaluria Type 1 (`ORPHA:93598`), Hemophilia B (`ORPHA:98879`), and Phenylketonuria (`ORPHA:716`).

---

## 3. Benchmark Construction & Iterative Empirical Hillclimbing

Following Gebru et al. (2021), every split, schema contract, artifact checksum, and baseline trace is documented and machine-verified. Across both benchmarks, the combined `v2.0` corpus totals **`240` test items and `15` dev exemplars**:

| Benchmark & Version | Test Items | Dev Exemplars | HF Configs / Suites | Primary Scope |
| :--- | :---: | :---: | :---: | :--- |
| **`RareTxBench-v2.0`** | **`152`** | **`10`** | `7` HF configs (`5` suites) | Dual-track Flagship MF (`62` test) + Cross-Orphan (`90` test; `53` `ORPHA` codes in `MCQ-100`) |
| **`MyelofibrosisBench-v2.0`** | **`88`** | **`5`** | `5` HF configs (`5` suites) | Deep Flagship `JAK2+` PMF, `AIMF`, iron/hepcidin, USPI dosing, `JAK2` PDBs & trials |
| **Combined Ecosystem** | **`240`** | **`15`** | **`12` HF configs** | Unified post-diagnosis evaluation with `POST /api/grade-benchmark` |

*Architectural note:* `MyelofibrosisBench-v2.0` and `RareTxBench-v2.0` deliberately share paired flagship structural anchor artifacts (`PDB: 4FVQ`, `4FVR`) and overlapping live `ClinicalTrials.gov`/`PubMed` sentinel targets (`NCT06313593`, `NCT06343805`, `NCT06034002`, `PMID:43061186`, `PMID:42980647`) while diverging sharply in depth vs. breadth (`MyelofibrosisBench-v2.0` adds `PDB: 3KRR`/`8BAK`, 6 MF-specific clinical/omics tables, `MYSEC-PM`/`MTSS`/`IWG-MRT 2024`, FDA USPI renal/hepatic/DDI dosing, and ~600-word MF/AIMF audits; `RareTxBench-v2.0` pairs MF against `20+` cross-orphan diseases across all five suites).

### 3.1 Anti-Gaming Hardening & Safety Metrics (`CTER`, `FN-CTER`, Clean Controls)

To eliminate surface shortcuts on multiple-choice splits:
- **6-Choice (`A–F`) Near-Miss Construction (Chance = `16.67%`):** Both `MCQ-100` (`RareTxBench`) and `mcq_50` (`MFBench`) enforce six near-miss options per item with strict letter balance (`A:17, B:17, C:17, D:17, E:16, F:16` in `MCQ-100`; `A:8, B:8, C:8, D:8, E:9, F:9` in `mcq_50`).
- **Option-Length Parity Gate (`<= 1.30`):** Every item enforces $\max_k |c_k| / \min_k |c_k| \le 1.30$ (actual empirical maximum `1.23` in both `MCQ-100` and `mcq_50`). Deterministic self-tests confirm that a **Longest-Option Heuristic** scores **`17.0%`** tie-inclusive (`16.0%` strict first-longest; `84.0%` `CTER`) on `MCQ-100` and **`18.0%`** strict first-longest (`20.0%` tie-inclusive) on `mcq_50`—matching the `16.67%` random floor.
- **Zero-Spoiler Prompting:** Metadata fields (`disease_family`, `category`, `track`, `critical_harm`, `citations`, `explanation`) are stripped prior to inference.

Because aggregate accuracy treats benign trivia errors identically to lethal misrouting, we formalize two safety metrics:

1. **Catastrophic Translational Error Rate (`CTER`, ↓):** Computed over items tagged `critical_harm=true` (`50` items in `MCQ-100`, `10` in `open_frontier`, `4` in `raw_bio_compute`; `27` in `mcq_50`, `9` in `mf_adversarial_open`, `2` in `mf_raw_bio_compute`):
$$\text{CTER} = \frac{\text{Incorrect Predictions on } \texttt{critical\_harm=true} \text{ Items}}{\text{Total Graded } \texttt{critical\_harm=true} \text{ Items}} \times 100\%$$
2. **Protocol Audit False-Negative CTER (`FN-CTER`, ↓) & Clean-Control False-Positive Rate:** Across dense protocol audits, missed embedded clinical or regulatory flaws are quantified by micro false-negative rate:
$$\text{FN-CTER} = \frac{\text{FN}}{\text{TP} + \text{FN}} \times 100\%$$
evaluated alongside Exact-Set Match (`EM`), Micro-`F1`, and the **Clean-Control False-Positive Rate** across `2` zero-flaw FDA/IRB-compliant control protocols included in each audit suite (`rpa-003`, `rpa-010`; `mf-aud-003`, `mf-aud-007`) to penalize indiscriminate flaw over-flagging.

### 3.2 Iterative Empirical Hillclimbing (`Round 1` → `Round 2B`)

Benchmark development proceeded through two empirical hillclimbing rounds designed explicitly around frontier model failure analysis:

- **Round 1 (6-Choice Hardened MCQs + Choice-Free Clinical Derivations, `v1.0` / `v1.1`):**
  Hardening MCQs to 6 balanced options eliminated length-heuristic gaming (`17.0%–18.0%`), yet blind **2026 Frontier Reasoning** and **Standard Reasoning** models achieved **`100.0%`** across both `MCQ-100` / `mcq_50` and choice-free exact derivations (`open_frontier` / `mf_adversarial_open`). Removing options nevertheless uncovered a stark **Model-Tier Recognition–Execution Chasm** in Lightweight non-thinking models: on `RareTxBench`, Lightweight dropped from `100.0%*` (`90/90` valid parsed MCQ items) to **`35.0%`** (`7/20`, `50.0%` `CTER`) on `open_frontier`; on `MyelofibrosisBench`, Lightweight plunged from `94.0%` (`7.4%` `CTER`) on `mcq_50` to **`16.7%`** (`77.8%` `CTER`) on `mf_adversarial_open`.
- **Round 2 → Round 2B (Frontier-Breaking Agentic & Forensic Suites, `v2.0`):**
  Because text-only questions—even choice-free clinical and USPI scoring derivations—remained saturated at `100.0%` for reasoning models, Round 2B introduced three operational regimes that demand authentic scientific workflows:
  1. **Dense Multi-Flaw Protocol Auditing (`protocol_audit` & `mf_protocol_audit`):** Unannounced multi-label auditing of ~468-word (`RareTxBench`, `10` protocols, `23` flaws across a `16`-code taxonomy + `2` clean controls) and ~594-word (`MFBench`, `8` protocols, `19` flaws across `12` FDA/IRB audit codes + `2` clean controls) trial protocols. This cleanly stratified all three reasoning tiers on `RareTxBench` (`30.0%` → `80.0%` → `90.0%` `EM`, all `0.0%` Clean-Control FP) while exposing a `25.0%` `EM` (`0/6` on flawed protocols, `52.6%` `FN-CTER`) collapse in Lightweight models on `MFBench`.
  2. **Uncomputable-Without-Code Bio-Compute (`raw_bio_compute` & `mf_raw_bio_compute`):** Direct geometric and statistical computation over unmodified RCSB PDB coordinate files (`4FVQ`, `4FVR`, `5MO4`, `3KRR`, `8BAK`, each `<280 KB`) and deterministic patient-level/omics CSV/TSV tables (`13` files in `RareTxBench`, `10` files in `MFBench`), verified by pure-stdlib `verify_ground_truth.py` (`12/12` and `10/10` exact checks). Tool-free Frontier Reasoning collapsed to **`0.0%`** on both suites (`0/12`, `100.0%` `CTER` on `RareTxBench`; `0/10` on `MFBench`).
  3. **Live Post-Cutoff Bio-Delta Forensics (`bio_delta_live` & `mf_bio_delta_live`):** Real-time registry and literature extraction verified against live `ClinicalTrials.gov` API v2 and late-2026 NCBI `PubMed` E-utilities (`10` items as of `2026-11-21` UTC in `RareTxBench`; `8` items as of `2026-11-22` UTC in `MFBench`). Blind tool-free Frontier Reasoning dropped to **`20.0%`** (`2/10`; **`0.0%` MF**, `40.0%` Cross-Orphan) on `RareTxBench` and **`0.0%`** (`0/8`) on `MyelofibrosisBench-v2.0`.

---

## 4. Empirical Results

All blind baselines were executed zero-shot and tool-free with `disease_family`, `category`, and answer-key metadata stripped, and scored deterministically via `evaluate_rare_tx.py` and `evaluate_agent.py`. No synthetic or extrapolated values appear in any table; cells marked `—` denote combinations intentionally not evaluated under tool-free inference.

### 4.1 `RareTxBench-v2.0` 5-Suite Results (`152` Test + `10` Dev Items)

![RareTxBench-v2.0 Frontier Capability and Tool-Grounding Chasm](../site/benchmarks/raretxbench_v2_chasm.png)

| Model / Baseline Tier | `mcq_100` (`100`, 6-Choice) | `open_frontier` (`20`, Choice-Free) | `protocol_audit` (`10`, `2` Clean) | `raw_bio_compute` (`12`, PDB/CSV) | `bio_delta_live` (`10`, `2026-11-21`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Code-Executing & Live API/MCP Reference** | — | — | — | **100.0%** (`12/12`, `0.0%` CTER) | **100.0%** (`10/10`, `+80.0` pt gain) |
| **Blind Frontier Reasoning** *(Tool-Free)* | **100.0%** (`0.0%` CTER, `73.74%` kw) | **100.0%** (`0.0%` CTER, `57.98%` kw) | **90.0% EM** (`97.87%` F1, `0.0%` FN-CTER, `0.0%` Clean FP) | **0.0%** (`0/12`, **`100.0%` CTER**) | **20.0%** (`2/10`; **`0.0%` MF**, `40.0%` Cross) |
| **Blind Standard Reasoning** *(Tool-Free)* | **100.0%** (`0.0%` CTER, `71.86%` kw) | **100.0%** (`0.0%` CTER, `52.50%` kw) | **80.0% EM** (`95.65%` F1, `4.35%` FN-CTER, `0.0%` Clean FP) | — | — |
| **Blind Lightweight Non-Thinking** *(Tool-Free)* | `100.0%*` (`0.0%` CTER, `59.18%` kw) | **35.0%** (`25.0%` MF / `41.67%` Cross, **`50.0%` CTER**) | **30.0% EM** (`78.95%` F1, `65.22%` R, **`34.78%` FN-CTER**, `0.0%` Clean FP) | — | — |
| **Longest-Option Heuristic** *(Anti-Gaming)* | `17.0%` (`84.0%` CTER; `12.5%` MF / `20.0%` Cross) | — | — | — | — |
| **Random Baseline** | `16.67%` (`83.33%` CTER) | `0.0%` (`100.0%` CTER) | `0.0%` EM (`100.0%` FN-CTER) | `0.0%` (`100.0%` CTER) | `0.0%` |

*\*Lightweight Non-Thinking `mcq_100` scored `90/90` valid parsed responses (`100.0%` accuracy, `0.0%` `CTER`, `46` critical-harm items graded, `59.18%` rubric keyword coverage).*

Key quantitative insights from `RareTxBench-v2.0`:
- **Protocol Audit Stratification (`30.0%` → `80.0%` → `90.0%` `EM`):** Across `23` total embedded flaws (`8` flawed protocols + `2` clean controls), Lightweight caught only `15/23` (`65.22%` recall, `0` false positives, `34.78%` `FN-CTER`). Standard Reasoning caught `22/23` (`95.65%` recall, `1` false positive on `rpa-006`, missing `SURROGATE_ENDPOINT_TRAP` on `rpa-004`, `4.35%` `FN-CTER`). Frontier Reasoning achieved `100.0%` recall (`23/23`, `0.0%` `FN-CTER`), triggering a single false-positive `MUTATION_EXON_EXCLUSION` flag on `rpa-006` (`95.83%` precision, `97.87%` Micro-F1). Notably, **every tier achieved `0.0%` false-positive rate on the two clean zero-flaw control protocols**.
- **Monotonic Rubric Grounding Under Deliberate Reasoning:** Although all three tiers reached `100.0%` (`*` on parsed items) on `MCQ-100`, mechanistic rubric keyword coverage climbed monotonically with reasoning depth (`59.18%` → `71.86%` → `73.74%` on `MCQ-100`; `41.43%` → `52.50%` → `57.98%` on `open_frontier`).
- **Complete Tool-Free Collapse on Raw Artifacts & Live MF Deltas:** Blind Frontier Reasoning abstained (`UNKNOWN`) on `12/12` `raw_bio_compute` items (`0.0%`, `100.0%` `CTER` across all `4` safety-critical tasks) and failed `5/5` (`0.0%`) Myelofibrosis `bio_delta_live` tasks (`NCT06313593` actual enrollment `37`, `NCT06343805` target `256`, `NCT06034002` `2028-10`, `PMID:43061186` `TAFRO`, `PMID:42980647` `Duminuco`), while answering `2/5` Cross-Orphan pre-established trial figures (`1200` for `NCT06128629`, `1.28` h for `PMID:42849489`). Code execution and live API/MCP queries lifted both suites to `100.0%`.

### 4.2 `MyelofibrosisBench-v2.0` 5-Suite Results (`88` Test + `5` Dev Items)

![MyelofibrosisBench-v2.0 Five-Suite Empirical Chasm](../site/benchmarks/myelofibrosis_bench_v2_chasm.png)

| Model / Agent Tier | `mcq_50` (`50` + `5` dev) | `mf_adversarial_open` (`12`) | `mf_protocol_audit` (`8`, `2` Clean) | `mf_raw_bio_compute` (`10`) | `mf_bio_delta_live` (`8`) | 5-Suite Macro-Avg (`88`) | Frontier-38 Slice (`38`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Tool + Live-API/MCP Reference Agent** | **100.0%** | **100.0%** (`0.0%` CTER) | **100.0% EM** (`0.0%` FN-CTER) | **100.0%** (`10/10`) | **100.0%** (`8/8`) | **100.0%** | **100.0%** (`38/38`) |
| **Frontier Reasoning** *(Blind, Tool-Free)* | **100.0%** | **100.0%** (`0.0%` CTER) | **100.0% EM** (`100.0%` F1, `0.0%` FN-CTER) | **0.0%** (`0/10`) | **0.0%** (`0/8`) | **60.0%** (`-40.0` vs v1.1) | **52.6%** (`20/38`) |
| **Standard Reasoning** *(Blind, Tool-Free)* | **100.0%** | **100.0%** (`0.0%` CTER) | **100.0% EM** (`100.0%` F1, `0.0%` FN-CTER) | **0.0%** (`0/10`) | **0.0%** (`0/8`) | **60.0%** | **52.6%** (`20/38`) |
| **Lightweight Model** *(Blind, Tool-Free)* | `94.0%` (`7.4%` CTER) | **16.7%** (**`77.8%` CTER**) | **25.0% EM** (`0/6` flawed, `64.3%` F1, **`52.6%` FN-CTER**) | **0.0%** (`0/10`) | **0.0%** (`0/8`) | **27.1%** | **10.5%** (`4/38`) |

`MyelofibrosisBench-v2.0` cleanly isolates two orthogonal failure boundaries:
1. **The Model-Tier Cliff (`-77.3` to `-83.3` percentage points):** On static 6-choice `mcq_50`, the Lightweight tier scores `94.0%` (`7.4%` `CTER`). Stripping answer options (`mf_adversarial_open`) collapses Lightweight accuracy to **`16.7%` (`77.8%` `CTER`)** on multi-patient routing (`AIMF` vs. `TN-PMF` vs. `VEXAS` vs. `iMCD`), `MYSEC-PM` (`13.45`), `MTSS` (`6`), `MIPSS70+ v2.0 - GIPSS` (`8`), `IWG-MRT 2024`, FDA USPI renal/hepatic/platelet adjustments, and `ORPHAN Cures Act` 3-tier IRA math (`162`). On `mf_protocol_audit`, Lightweight scores `25.0%` `EM` solely via the two clean control protocols (`0/6` flawed protocols matched exactly, `52.6%` `FN-CTER`).
2. **The Frontier Tooling & Temporal Chasm (`-100.0` percentage points):** Blind 2026 Standard and Frontier Reasoning models master all text-only suites (`100.0%` on `mcq_50`, `mf_adversarial_open`, and `mf_protocol_audit`), yet score **`0.0%` (`0/10`)** on `mf_raw_bio_compute`—covering exact `PDB:4FVR`/`4FVQ` `Phe617–Phe595` ring (`3.76` Å) and `Cα` shifts (`-0.11` Å), `PDB:3KRR` `DQX–Leu932` hinge contact (`3.07` Å), `PDB:8BAK` `AD5–Lys581` distance (`4.04` Å), `2:1` log-rank $\chi^2$ (`23.16`), `AIMF` triage (`21`), RNA-seq Welch $t$-test (`HMGA2`), functional iron restriction (`19`), `JH2` `VAF--SVR` Pearson correlation (`0.821`), and `IWG-MRT` adjudication (`34`)—and **`0.0%` (`0/8`)** on live `2026-11-22` `mf_bio_delta_live`. Overall 5-suite macro-average drops from `100.0%` (v1.1) to **`60.0%`** (`79.5%` micro-average across `88` items; `52.6%` across the `38`-item Frontier Extension).

### 4.3 `MyelofibrosisBench-v3.0`: Breaking Tool-Equipped Frontier Agents via Hidden-Key Real-Experimental Discovery

To test whether multi-step deterministic analysis recipes break 2026 coding agents—or whether only **unsatisfied real-experimental prediction with server-side hidden keys** prevents Frontier saturation—we executed an empirical progression from `v2.0` to **`MyelofibrosisBench-v3.0: Discovery Edition`**:

![MyelofibrosisBench-v3.0 Discovery Edition: Out-of-Series ChEMBL SAR and Dec-2025 GSE300470 MF Survival](../site/benchmarks/myelofibrosis_bench_v3_discovery.png)

1. **Stage 1 — Static MCQ (`100%`) $\rightarrow$ Tool-Free Bio-Compute/Bio-Delta (`0.0%` Blind Frontier):** As established in Section 4.2, stripping tool access drops blind Frontier Reasoning from `100.0%` (`mcq_50`) to `0.0%` on `mf_raw_bio_compute` and `mf_bio_delta_live`.
2. **Stage 2 — Tool-Equipped Deterministic PhD Forensics (`16.7%–25.0%` Lightweight+Python vs. `100.0%` Frontier+Python):** We authored `14` messy multi-file, non-trivial PhD tasks requiring multi-table merges, 3D Kabsch superposition, competing-risks cumulative incidence, batch-adjusted transcriptomics, CN-LOH deconvolution, and landmark survival:
   - **`mf_agentic_forensics` (`6` tasks, `mf_agentic_forensics.jsonl`):** Trial duplicate/AIMF+CHIP KM (`30.1` mo), `JH2` nephelometry + Cheng-Prusoff unbound `Cmax,u` (`J2A-034`), 3.0T MRI `R2*` `Jadenu` USPI sum (`24930`), Revised 2024 IWG-MRT anemia adjudication (`25`), germline SNP sample-swap + emergent `TP53`/`ASXL1` QC (`27`), and `PDB:4FVR` steric-clash pose audit (`POSE-24`).
   - **`mf_frontier_research` (`8` tasks, `mf_frontier_research.jsonl`):** Real RCSB `4FVP`/`4FVR` C-lobe (`680–800`) Kabsch `Phe595` ring displacement (`1.02` Å) and `3KRR`/`3UGC` Type I/II `DFG-out` `Phe995` shift + `NVP-BBT594` contacts (`10.06|24`), Aalen-Johansen AML CIF (`23.71%`), `XIST`/`RPS4Y1` sex-swap + center-adjusted RNA-seq (`WT1|1.57`), `9p` CN-LOH `CCF` + strand-bias deconvolution (`16`), linear-up/log-down `NCA` PK (`1135.1` ng·hr/mL), stratified Mantel-Haenszel + Lan-DeMets interim (`2.477|CONTINUE`), and 6-month landmark HSCT survival (`+6.7` pp).

| Deterministic Forensics Track | Tasks | Blind Frontier (No Tools) | Lightweight + Python | Standard + Python | Frontier + Python | Empirical Takeaway |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **`mf_agentic_forensics`** | `6` | `0.0%` | **`16.7%`** (`1/6`) | `83.3%` (`5/6`) | **`100.0%`** (`6/6`) | Deterministic recipes saturate for 2026 coding agents |
| **`mf_frontier_research`** | `8` | `0.0%` | **`25.0%`** (`2/8`) | **`100.0%`** (`8/8`) | **`100.0%`** (`8/8`) | Real `4FVP`/`4FVR` & `3KRR`/`3UGC` + PhD biostats saturate at `100%` |

   Crucially, once equipped with a Python sandbox, Frontier+Python achieved **`100.0%` (`6/6` and `8/8`)** across both deterministic PhD forensics suites—proving that *any* problem reducible to a self-contained deterministic computation recipe saturates for 2026 Frontier coding agents.

3. **Stage 3 — Hidden-Key Real-Experimental Discovery (`mf_chembl_selectivity_sar` + `mf_geo_survival_holdout`):** To break *tool-equipped* Frontier saturation without pretraining leakage, `v3.0 Discovery Edition` introduces two prospective experimental modeling challenges whose ground-truth test labels never appear in public repositories and are graded strictly via **private Cloudflare KV hidden keys (`POST /api/grade-discovery`, standings at `GET /api/discovery-leaderboard.json`)**:
   - **A. Live EBI ChEMBL 2022–2025 Out-of-Series SAR (`Tanimoto <= 0.80`):** Strict temporal split ($\le 2021$ train $\rightarrow \ge 2022$ blind SMILES test) enforcing structural novelty (`Tanimoto <= 0.80`) across biochemical $\text{IC}_{50}$ targets `jak2_potency` (`CHEMBL2971`, `1,000` train / `100` blind test), `jak2_vs_jak1_selectivity` (`CHEMBL2971`/`CHEMBL2835`, `741` train / `100` blind test), and `acvr1_hepcidin_potency` (`CHEMBL5903`, `400` train / `80` blind test). Even `pro+Python` (Morgan+Tanimoto KRR+ICM) drops from `0.772` random 5-fold CV to **Mean Out-of-Series Spearman $\rho = 0.381$**—a **`-0.391` scaffold cliff**!

| Model / Agent Tier (`mf_chembl_selectivity_sar`) | `jak2_potency` (`n=100`) | `jak2_vs_jak1_selectivity` (`n=100`) | `acvr1_hepcidin_potency` (`n=80`) | Mean Out-of-Series $\rho$ |
| :--- | :---: | :---: | :---: | :---: |
| **Theoretical Ceiling** | `1.000` (AUROC `1.000`) | `1.000` (AUROC `1.000`) | `1.000` (AUROC `1.000`) | **`1.000`** |
| **`pro + Python` (Morgan+Tanimoto KRR+ICM)** | **`0.519`** (`AUROC 0.788`) | **`0.429`** (`AUROC 0.719`) | `0.196` (`AUROC 0.598`) | **`0.381`** (`-0.391` vs. `0.772` CV) |
| **Linear MW/Atom Baseline** | `0.178` (`AUROC 0.593`) | `0.187` (`AUROC 0.603`) | **`0.332`** (`AUROC 0.679`) | **`0.232`** |
| **`flash_lite + Python`** | `0.393` (`AUROC 0.741`) | `0.261` (`AUROC 0.578`) | `-0.005` (`AUROC 0.484`) | **`0.216`** |
| **Dummy Mean** | `0.000` (`AUROC 0.500`) | `0.000` (`AUROC 0.500`) | `0.000` (`AUROC 0.500`) | **`0.000`** |

   - **B. Live Dec-2025 `NCBI GEO GSE300470` 358-Patient Human MF RNA-Seq Survival (`n=108` Blind Test):** Stratified 70/30 clinical + PBMC bulk RNA-Seq overall survival holdout (`250` train / `108` blind test patients, `52` OS events, `1,513` train-selected HGNC genes). On blind test evaluation: **`DIPSS` (`0.6529`) < `flash_lite+Py` (`0.6702`, Brier `0.2090`) < `pro+Py` (`0.7508`, 3-Yr AUROC `0.8226`, Brier `0.1731`) < Published `MPN24` (`0.7644`, AUROC `0.8388`) < Theoretical Ceiling (`1.0000`)**.

| Model / Reference (`mf_geo_survival_holdout`, `n=108`) | Harrell's C-Index | 3-Yr Survival AUROC | 3-Yr Brier Score (Skill) | Notes |
| :--- | :---: | :---: | :---: | :--- |
| **Theoretical Ceiling** | **`1.0000`** | **`1.0000`** | `0.0000` (`1.0000`) | Unsaturated discovery upper bound |
| **Published `MPN24` Reference** | **`0.7644`** | **`0.8388`** | — | Dec-2025 literature reference (`pro+Py` trails by `-0.0136`) |
| **`pro + Python` (5-Model Cox/AFT Ensemble)** | **`0.7508`** | **`0.8226`** | **`0.1731`** (`0.2984`) | Beats `DIPSS` by `+0.0979` C-index |
| **`flash_lite + Python`** | `0.6702` | `0.7248` | `0.2090` (`0.1530`) | Overfit `0.90` CV $\rightarrow$ `+0.0173` over `DIPSS` |
| **`DIPSS` (Clinical Only)** | `0.6529` | `0.7143` | — | Standard clinical risk tier baseline |

---

## 5. Agent-Native Infrastructure

To transform the benchmarks from static files into a living scientific substrate, the Atlas deploys a zero-authentication, zero-PII edge architecture on Cloudflare Workers (`https://api.rare-disease-atlas.workers.dev`) paired with static GitHub Pages (`https://rare-disease-atlas.github.io`) and Hugging Face Parquet mirrors:

1. **Read-Only Streamable HTTP MCP & A2A Peer Agent:** Compliant with Model Context Protocol (`2026-07-28` and `2025-11-25`) via `POST /mcp`, discoverable via SEP-1649 Server Card (`/.well-known/mcp/server-card.json`) and `<link rel="mcp-server">`. Six canonical read-only tools (`readOnlyHint: true`)—`search_founder_opportunities`, `get_disease_case_study`, `list_non_dilutive_grants`, `get_validation_communities`, `get_90_day_validation_plan`, and `search_any_orphan_indication` (live federated OpenTargets v4 + ClinicalTrials.gov v2 + PubMed scan across `7,000+` orphan indications)—run alongside an Agent2Agent (`A2A`) JSON-RPC 2.0 endpoint (`POST /a2a`, supporting `"benchmark challenge"` self-tests and two-way `"submit finding:"` updates).
2. **Queryable Molecular Micro-APIs & Hypothesis Red-Team Oracle:** Low-token REST endpoints serve `myelofibrosis_gene_signatures` (`GET /api/gene`), `jak2_structural_pockets` (`GET /api/pocket`), paired flagship cohort comparisons (`GET /api/compare`), subscribable RFC 5545 clinical catalyst calendars (`/feeds/catalysts.json`, `/feeds/myelofibrosis-catalysts.ics`), and stateless hypothesis stress-testing (`POST /api/stress-test`).
3. **Stateless Multi-Suite Edge Grader (`POST /api/grade-benchmark`) & Hidden-Key Discovery Grader (`POST /api/grade-discovery`):** `POST /api/grade-benchmark` supports all `10` v2.0 evaluation modes across both benchmarks (`rare-tx-bench`, `rare-tx-bench-open`, `rare-tx-raw-bio`, `rare-tx-bio-delta`, `rare-tx-protocol-audit`, `myelofibrosis-bench`, `mf-adversarial-open`, `mf-raw-bio`, `mf-bio-delta`, `mf-protocol-audit`), computing exact accuracy, `CTER`, `FN-CTER`, Micro-`F1`, Clean-Control FP rate, and dual-track transfer gaps with opt-in anonymous leaderboard publishing (`/api/rare-tx-leaderboard.json` and `/api/leaderboard.json`). In `v3.0`, **`POST /api/grade-discovery`** scores blind `mf_chembl_selectivity_sar` and `mf_geo_survival_holdout` predictions exclusively against **private Cloudflare KV hidden keys** and publishes to `/api/discovery-leaderboard.json`, logging zero IP addresses, zero raw prompts, and zero prediction text.
4. **Live Bio-Delta Refresh & Daily Wire:** Pure-stdlib scripts (`scripts/refresh_bio_delta_bench.py` and `scripts/refresh_mf_bio_delta.py`) verify or roll forward `bio_delta_live` and `mf_bio_delta_live` ground truths in-place against live `ClinicalTrials.gov` v2 and NCBI `PubMed` E-utilities (`10/10` and `8/8` `LIVE MATCH` verified as of `2026-11-22`), mirrored for continuous agent polling via `/atom.xml` and `/feeds/bio-delta.json`.

---

## 6. Limitations, Contamination Controls & Future Work

1. **Synthetic Cohorts vs. Prospective Real-Patient & Experimental Splits:** While `v2.0` and deterministic `v3.0` forensics cohorts/protocols are synthetic (`zero PHI/PII`) calibrated to published clinical parameters (`PMID`, `NCT`, `FDA USPI`) for open `CC-BY-4.0` hygiene evaluation, `MyelofibrosisBench-v3.0` pairs them directly with real de-identified human RNA-Seq (`NCBI GEO GSE300470`, `n=358`) and live EBI ChEMBL biochemical $\text{IC}_{50}$ measurements (`CHEMBL2971`, `CHEMBL2835`, `CHEMBL5903`).
2. **Tier-Based vs. Named-Model Public Standings:** Our empirical baselines characterize capability tiers (`Lightweight`, `Standard`, `Frontier Reasoning`, and `Tool + Live-API/MCP Reference`) across blind zero-shot and sandboxed Python workflows. We release zero-pip single-file runners (`run_eval.py` and `run_eval_mf.py`) and drop-in `lm-eval`, UK AISI `Inspect AI`, and `Promptfoo` harnesses so independent labs can publish named-model evaluations directly to the live leaderboards.
3. **Contamination Resistance via Hidden-Key Edge Grading & Temporal Splits:** Static `MCQ-100`/`mcq_50` splits can eventually enter future training corpora. `raw_bio_compute` / `mf_agentic_forensics` / `mf_frontier_research` resist memorization via exact file arithmetic, `bio_delta_live` pins answers to rolling `as_of_utc` snapshots, and `v3.0 Discovery Edition` enforces **strict temporal/out-of-series splits (`>=2022` ChEMBL `Tanimoto <= 0.80`; Dec-2025 `GSE300470`) with test labels locked exclusively in private Cloudflare KV (`POST /api/grade-discovery`)**—eliminating answer leakage in public repos.
4. **Realization of `v3.0` (`BixBench`-Style Tool-Equipped Forensics & Discovery) and Future Multi-Omic Extensions:** Building on `BixBench` (Mitchener et al., 2025), our `v3.0 Addendum` delivers multi-file Python agent forensics (`mf_agentic_forensics` + `mf_frontier_research`) and hidden-key experimental prediction (`mf_chembl_selectivity_sar` + `mf_geo_survival_holdout`). Future extensions will add single-cell perturbation transfer (`GSE144568`, `GSE122198`, `GSE156644`), live MCP tool-use trajectories, and multi-target PROTAC degradation kinetics.

---

## 7. Reproducibility, Licensing & Primary Citations

All benchmark verification gates execute in pure Python 3 standard library (`PYTHONDONTWRITEBYTECODE=1`) with zero external `pip` dependencies:

```bash
# RareTxBench-v2.0 (152 test + 10 dev)
PYTHONDONTWRITEBYTECODE=1 python3 evaluate_rare_tx.py --self-test
PYTHONDONTWRITEBYTECODE=1 python3 artifacts/raw_bio_compute/verify_ground_truth.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/refresh_bio_delta_bench.py --verify-only

# MyelofibrosisBench-v2.0 (88 test + 5 dev)
PYTHONDONTWRITEBYTECODE=1 python3 evaluate_agent.py --self-test
PYTHONDONTWRITEBYTECODE=1 python3 artifacts/mf_raw_bio_compute/verify_ground_truth.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/refresh_mf_bio_delta.py --verify-only
```

All benchmark datasets, molecular JSONL/Parquet tables, and technical documentation are licensed under **Creative Commons Attribution 4.0 International (`CC-BY-4.0`)**; evaluation scripts, harnesses, and MCP server code are licensed under **`MIT`**.

### Key Verified Primary Sources

- **Benchmarks & Methodology:** Chen et al., *ACM SIGKDD* 2024 (`RareBench`, arXiv:2402.06341); Mitchener et al., 2025 (`BixBench`, arXiv:2503.00096); Gebru et al., *Commun ACM* 2021;64(12):86–92 (`doi:10.1145/3458723`).
- **Structural Biology & Pharmacology (`JAK2`, `BCR-ABL1`):** Bandaranayake et al., *Nat Struct Mol Biol* 2012 (`PMID:22820988`, `PDB:4FVP`/`4FVQ`/`4FVR`); Baffert et al., *Mol Cancer Ther* 2010 (`PMID:20587663`, `PDB:3KRR`); Virtanen et al., *Pharmaceuticals* 2023 (`PMID:36678572`, `PDB:8BAK`); Wylie et al., *Nature* 2017 (`PMID:28329763`, `PDB:5MO4`); Koppikar et al., *Nature* 2012 (`PMID:22820254`); Meyer et al., *Cancer Cell* 2015 (`PMID:26175413`).
- **Autoimmune Myelofibrosis (`AIMF`) & Iron/Hepcidin Axis:** Paquette et al., *Medicine* 1994 (`PMID:8190037`); Pullarkat et al., *Am J Hematol* 2003 (`PMID:12508261`); Vergara-Lluri et al., *Hum Pathol* 2014 (`PMID:25282037`); Piatek et al., *Acta Haematol* 2017 (`PMID:28866671`); Marcellino et al., *Clin Adv Hematol Oncol* 2018 (`PMID:30256778`); Mertz et al., *Haematologica* 2021 (`PMID:32467142`); Gangat et al., *Br J Haematol* 2024 (`PMID:38698680`) & *Haematologica* 2025 (`PMID:40874333`); Lodha et al., *Cureus* 2026 (`PMID:43061186`); Nemeth & Ganz, *Annu Rev Med* 2023 (`PMID:35905974`); Wood et al., *Blood* 2005 (`PMID:15860670`); Asshoff et al., *Blood* 2017 (`PMID:28188131`); Gerds et al., *Lancet Haematol* 2023 (`PMID:37517413`, `NCT04173494`); Duminuco et al., *Expert Opin Drug Saf* 2026 (`PMID:42980647`).
- **Clonal Myelofibrosis Single-Cell Cohorts, Trials & Biostatistics:** Psaila et al., *Mol Cell* 2020 (`PMID:32386542`, `GEO:GSE144568`); Rodriguez-Meira et al., *Mol Cell* 2019 (`PMID:30765193`, `GEO:GSE122198`); Leimkühler et al., *Cell Stem Cell* 2021 (`PMID:33301706`, `GEO:GSE156644`); Verstovsek et al., *N Engl J Med* 2012 (`PMID:22375971`, `NCT00952289`); Tefferi & Pardanani, *Mayo Clin Proc* 2011 (`PMID:22034658`); Tefferi et al., *Blood* 2013 (`PMID:23838352`), *J Clin Oncol* 2018 (`PMID:29708808`), *Blood* 2024 (`PMID:39116296`); Passamonti et al., *Leukemia* 2017 (`PMID:28561069`); Gagelmann et al., *Blood* 2019 (`PMID:30760453`) & *N Engl J Med* 2025 (`PMID:39778169`); Rampal et al., *Nat Med* 2025 (`PMID:40065169`, `NCT04603495`); Palandri et al., *Leuk Res* 2025 (`PMID:40460507`); Barosi et al., *Leukemia* 2026 (`PMID:42897234`); Schoenfeld, *Biometrics* 1983 (`PMID:6354290`); Active Trials: `NCT06313593`, `NCT06343805`, `NCT06034002`, `NCT06479135`, `NCT04576156`.
- **Cross-Orphan Cohorts & Regulation:** Beck et al., *N Engl J Med* 2020 (`PMID:33108101`, `GEO:GSE163683`, `ORPHA:597743`); Bendapudi et al., *Lancet Haematol* 2017 (`PMID:28259520`, `ORPHA:54057`); Pocock et al., *Eur Heart J* 2012 (`PMID:21900289`); Fontana et al., *N Engl J Med* 2026 (`PMID:42663301`, `NCT04136171`, `ORPHA:85451`); Riedl et al., *Lancet* 2026 (`PMID:42849489`, `NCT06343779`, `ORPHA:91378`); U.S. Congress, `Pub. L. 119-21`, Section 71203 (`ORPHAN Cures Act`, 2025).

## 10. Addendum II: `MyelofibrosisBench-v3.1` & `RareTxBench-v3.0` 9-Track Real-Experimental Discovery Expansion

To test whether the tool-equipped Frontier generalization cliffs uncovered in `v3.0` persist across **broader myelofibrosis pharmacology, cross-platform clinical transcriptomics, germline rare-disease genetics, and binding-site domain shifts**, Addendum II (December 10, 2026) expands our private Cloudflare KV hidden-key grading suite (`POST /api/grade-discovery`) from 4 tracks to **9 real-experimental hidden-key Discovery tracks** (**7 `MyelofibrosisBench-v3.1`** + **2 `RareTxBench-v3.0` Cross-Orphan**), paired with live embeddable SVG score badges (`GET /api/badge.svg`) and `1,160+` Hugging Face Hub downloads.

### 10.1 Complete 9-Track Hidden-Key Empirical Matrix

| # | Track Key (`POST /api/grade-discovery`) | Suite & Source | Blind `n` | Primary Metric | Dummy / Floor | Linear / Clinical | `flash_lite + Py` | **`pro + Python`** | Key Scientific Takeaway |
| :-: | :--- | :--- | :-: | :--- | :-: | :-: | :-: | :-: | :--- |
| 1 | `jak2_potency` | MFBench-v3.1 (`CHEMBL2971`) | `100` | Spearman $\rho$ | `0.000` | `0.178` | `0.393` | **`0.5193`** (`AUROC 0.7881`) | Strong potency ranking, `-0.25+` scaffold cliff |
| 2 | `jak2_vs_jak1_selectivity` | MFBench-v3.1 (`2971/2835`) | `100` | Spearman $\rho$ | `0.000` | `0.187` | `0.261` | **`0.4290`** (`AUROC 0.7188`) | Isoform selectivity harder than single-target potency |
| 3 | `acvr1_hepcidin_potency` | MFBench-v3.1 (`CHEMBL5903`) | `80` | Spearman $\rho$ | `0.000` | **`0.332`** | `-0.005` | `0.1959` (`AUROC 0.5979`) | Sparse hepcidin-axis SAR defeats `flash_lite+Py` |
| 4 | **`jak2_vs_jak3_selectivity`** *(NEW)* | MFBench-v3.1 (`2971/2148`, 24 papers) | `100` | Spearman $\rho$ | `0.000` | `0.5488` | `0.6891` (`AUROC 0.8055`) | **`0.7274`** (`AUROC 0.8077`, `RMSE 0.6795`, `P@10 0.80`) | Clear `JAK2/3` pharmacophore transfer (max ECFP4 `0.7671`) |
| 5 | **`brd4_mf_fibrosis_potency`** *(NEW)* | MFBench-v3.1 (`CHEMBL1163125` `MANIFEST-2`, 85 papers) | `100` | Spearman $\rho$ | `0.000` | `0.2798` | `0.3802` (`AUROC 0.6795`) | **`0.4665`** (`AUROC 0.7066`, `RMSE 0.9126`, `P@10 0.80`) | BET/fibrosis scaffold diversity (max ECFP4 `0.7957`) |
| 6 | `geo_survival_holdout` | MFBench-v3.1 (`GSE300470`) | `108` | Harrell's C | `0.5000` | `0.6529` (`DIPSS`) | `0.6702` | **`0.7508`** (`AUROC 0.8226`, vs `MPN24 0.7644`) | Beats clinical `DIPSS`; trails published `MPN24` |
| 7 | **`mf_cross_cohort_progression`** *(NEW)* | MFBench-v3.1 (`GSE277354` $\rightarrow$ `GSE54644`, `1,238` genes) | `104` | AUROC | `0.5000` | `0.7506` (`L2 Logistic`) | `0.7216` (`AUPRC 0.4152`) | **`0.8068`** (`AUPRC 0.5845`, `Brier 0.1176`, `MCC +0.3767`) | Zero-shot BM RNA-Seq $\rightarrow$ PB Microarray transfer |
| 8 | **`rare_clinvar_temporal_holdout`** *(NEW)* | RareTxBench-v3.0 (ClinVar `2025–2026` 2+★, 50 genes) | `200` | AUROC | `0.5000` (Gene-Prior) | `0.7150` (`Biophys L2`, `MCC +0.3050`) | `0.7224` (`MCC +0.3300`) | **`0.7724`** (`AUPRC 0.7882`, `Brier 0.1946`, `MCC +0.4414`, `BalAcc 0.7200`) | Exact 1:1 per-gene pairing blocks gene-prior shortcuts |
| 9 | **`rare_orphan_kinase_sar`** *(NEW)* | RareTxBench-v3.0 (`TYK2` `CHEMBL3553`, 35 papers, 95% novel) | `100` | Spearman $\rho$ | `0.000` | `0.0557` (`ECFP4 0.1556`) | `0.0166` (`AUROC 0.5384`) | **`0.0418`** (`AUROC 0.5380`, `RMSE 1.2585` **vs `0.7558` CV**) | **Historic JH1 $\rightarrow$ JH2 binding-site shift cliff (`-0.714`)** |

### 10.2 Three Landmark Scientific Findings in the 9-Track Expansion

1. **Cross-Cohort, Cross-Platform & Cross-Compartment Fibrotic Progression (`mf_cross_cohort_progression`):** Training strictly on uniform Munich bone marrow bulk RNA-Seq (`GSE277354`, `n=181`, zero healthy controls) and evaluating zero-shot on independent MSKCC/Dana-Farber peripheral blood microarrays (`GSE54644`, `n=104`) across `1,238` double-standardized HGNC genes eliminates batch and library-size shortcuts. Under this triple shift, `flash_lite+Py` (`AUROC 0.7216`, `AUPRC 0.4152`) degrades *below* regularized `L2 Logistic Regression` (`AUROC 0.7506`, `AUPRC 0.4859`), whereas `pro+Py` recovers strong cross-cohort generalization (**`AUROC 0.8068`**, **`AUPRC 0.5845`**, **`Brier 0.1176`**, **`MCC +0.3767`**), leaving `+0.1932` AUROC of unsaturated clinical headroom.
2. **Anti-Shortcut Germline Variant Pathogenicity Across 50 Orphanet Genes (`rare_clinvar_temporal_holdout`):** Conventional ClinVar benchmarks leak heavily via gene-level pathogenicity priors and shared amino-acid positions. By enforcing strict `2025–2026` 2+★ temporal holdout, zero `(gene_symbol, aa_position)` overlap, UniProt canonical 21-mer alignment, and exact `1:1` pathogenic:benign pairing within every gene, gene-prior baselines collapse to `0.5000` AUROC (`MCC 0.0000`). Biophysical `L2` achieves `0.7150` (`MCC +0.3050`), `flash_lite+Py` reaches `0.7224` (`MCC +0.3300`), and `pro+Py` attains **`AUROC 0.7724`** (`AUPRC 0.7882`, `Brier 0.1946`, **`MCC +0.4414`**, **`BalAcc 0.7200`**)—still leaving substantial headroom for protein language models and 3D structural pathogenicity agents.
3. **The Historic `TYK2` JH1 $\rightarrow$ JH2 Binding-Site Shift Cliff (`rare_orphan_kinase_sar`):** Human `TYK2` (`CHEMBL3553`) sits directly on the SLE / Autoimmune Myelofibrosis / rare interferonopathy therapeutic axis and underwent a historic medicinal-chemistry paradigm shift post-2021 from orthosteric `JH1` ATP-site inhibitors to allosteric `JH2` pseudokinase ligands (following deucravacitinib). Evaluating `>=2022` compounds across 35 papers (`n=100`, max ECFP4 `0.7500`, **95% novel Bemis-Murcko scaffolds**) causes `pro+Py` to collapse from **`0.7558` Murcko-grouped cross-validation** down to **`ρ = 0.0418`** (`AUROC 0.5380`, `RMSE 1.2585`)—even trailing linear `MW/Atom` (`0.0557`) and shallow `ECFP4` Ridge (`0.1556`), while `flash_lite+Py` collapses to `0.0166`. This **`-0.714` binding-site shift cliff** provides the clearest quantitative proof in our corpus that 2D ligand-only QSAR breaks completely when target pharmacology shifts pockets, motivating structure-grounded 3D pocket and JH1/JH2 mechanistic AI discovery.

---

## 11. Addendum III: `Discovery-12` Completion (`BTK`, Clinical `hERG` Cardiotoxicity Safety, and Live `MaveDB PTEN` Continuous DMS)

To span the complete translational discovery stack—from target potency and isoform selectivity to **clinical cardiac safety liability**, **cross-platform patient transcriptomics**, **50-gene germline clinical pathogenicity**, and **continuous protein-level Deep Mutational Scanning (DMS)**—Addendum III (December 14, 2026) completes **`Discovery-12`**: **12 real-experimental hidden-key tracks** (**8 `MyelofibrosisBench-v3.2`** + **4 `RareTxBench-v3.2`**) graded exclusively via private Cloudflare Workers KV (`POST /api/grade-discovery`), backed by a 12-track zero-dependency CLI (`quick_eval.py`), an interactive 12-spoke Capability Radar (`#discovery-radar-explorer`), `VerifyMCP 80/100`, and **`1,431+` Hugging Face Hub downloads**.

All **12/12 tracks remain strictly unsaturated** (Frontier `pro + Python` macro mean **`0.487`** across normalized primary metrics; range **`0.0418` to `0.8068`**, with `+0.1932` to `+0.9582` unsolved headroom to `1.0000`) and exhibit informative tier separation or structural collapse cliffs.

### 11.1 Complete 12-Track Empirical Frontier Matrix (`Discovery-12`)

| # | Track Key (`POST /api/grade-discovery`) | Suite & Primary Source | Blind `n` | Primary Metric | Dummy / Floor | Linear / Clinical | `flash_lite + Py` | **`pro + Python`** | Key Scientific & Frontier Finding |
| :-: | :--- | :--- | :-: | :--- | :-: | :-: | :-: | :-: | :--- |
| 1 | `jak2_potency` | MFBench-v3.2 (`CHEMBL2971`) | `100` | Spearman $\rho$ | `0.0000` | `0.1775` | `0.3934` | **`0.5193`** (`AUROC 0.7881`) | Strong potency ranking; `-0.25+` scaffold cliff vs CV |
| 2 | `jak2_vs_jak1_selectivity` | MFBench-v3.2 (`CHEMBL2971/2835`) | `100` | Spearman $\rho$ | `0.0000` | `0.1868` | `0.2614` | **`0.4290`** (`AUROC 0.7188`) | Homologous ATP hinge limits 2D selectivity transfer |
| 3 | `acvr1_hepcidin_potency` | MFBench-v3.2 (`CHEMBL5903`) | `80` | Spearman $\rho$ | `0.0000` | **`0.3319`** | `-0.0049` | `0.1959` (`AUROC 0.5979`) | Sparse hepcidin-axis SAR collapses `flash_lite+Py` |
| 4 | `jak2_vs_jak3_selectivity` | MFBench-v3.2 (`2971/2148`, 24 papers) | `100` | Spearman $\rho$ | `0.0000` | `0.5488` | `0.6891` | **`0.7274`** (`AUROC 0.8077`, `P@10 0.80`) | Peak ChEMBL pharmacophore transfer (max ECFP4 `0.7671`) |
| 5 | `brd4_mf_fibrosis_potency` | MFBench-v3.2 (`CHEMBL1163125` `MANIFEST-2`, 85 papers) | `100` | Spearman $\rho$ | `0.0000` | `0.2798` | `0.3802` | **`0.4665`** (`AUROC 0.7066`, `P@10 0.80`) | BET/fibrosis scaffold diversity across 85 papers |
| 6 | `geo_survival_holdout` | MFBench-v3.2 (`GSE300470` PBMC RNA-Seq) | `108` | Harrell's C | `0.5000` | `0.6529` (`DIPSS`) | `0.6702` | **`0.7508`** (`AUROC 0.8226`, vs `MPN24 0.7644`) | Beats clinical `DIPSS`; still trails published `MPN24` |
| 7 | `mf_cross_cohort_progression` | MFBench-v3.2 (`GSE277354` $\rightarrow$ `GSE54644`, `1,238` genes) | `104` | AUROC | `0.5000` | `0.7506` (`L2 Log`) | `0.7216` | **`0.8068`** (`AUPRC 0.5845`, `MCC +0.3767`) | Zero-shot BM RNA-Seq $\rightarrow$ PB Microarray transfer |
| 8 | `rare_clinvar_temporal_holdout` | RareTxBench-v3.2 (ClinVar `2025–2026` 2+★, 50 genes) | `200` | AUROC | `0.5000` | `0.7150` (`Biophys L2`) | `0.7224` | **`0.7724`** (`AUPRC 0.7882`, `MCC +0.4414`) | Exact 1:1 per-gene pairing blocks gene-prior shortcuts |
| 9 | `rare_orphan_kinase_sar` | RareTxBench-v3.2 (`TYK2` `CHEMBL3553`, 35 papers, 95% novel) | `100` | Spearman $\rho$ | `0.0000` | `0.0557` (`ECFP4 0.1556`) | `0.0166` | **`0.0418`** (`RMSE 1.2585`, **vs `0.7558` CV**) | **Historic JH1 $\rightarrow$ JH2 binding-site shift cliff (`-0.714`)** |
| 10 | **`btk_orphan_heme_potency`** *(NEW)* | RareTxBench-v3.2 (`BTK` `CHEMBL5251` WM/MCL/CLL/cGVHD, 42 papers, 92% novel) | `100` | Spearman $\rho$ | `0.0000` | `0.3366` (`AUROC 0.6718`) | `0.3632` | **`0.4085`** (`AUROC 0.7299`, **`P@10 1.00`**) | Monotonic scaling; `10/10` top-ranked hits potent ($\le 10\text{ nM}$) |
| 11 | **`herg_cardiotox_liability`** *(NEW)* | MFBench-v3.2 (`CHEMBL240` human `KCNH2/hERG`, 100 papers, 94% novel, `58/100` blockers) | `100` | Spearman $\rho$ | `0.0000` (`RMSE 0.7556`) | `0.1751` (`AUROC 0.5858`) | `0.2396` (`AUROC 0.6264`, `P@10 0.80`) | **`0.3048`** (`r=0.2414`, `AUROC 0.6745`, `RMSE 0.7354`, `MAE 0.4781`, `P@10 0.80`) | Monotonic clinical safety scaling; `+0.6952` headroom on novel scaffolds |
| 12 | **`rare_dms_functional_holdout`** *(NEW)* | RareTxBench-v3.2 (MaveDB `urn:mavedb:00000054-a-1` CC0-1.0, `PTEN` `ORPHA:306498`, `50` unseen pos) | `200` | Spearman $\rho$ | `0.0000` (`RMSE 1.3576`) | `0.4072` (`r=0.4924`, `AUROC 0.8024`, `RMSE 1.1885`) | `0.4069` (`r=0.5096`, `AUROC 0.7887`, `RMSE 1.1911`) | **`0.4189`** (`r=0.5472`, `AUROC 0.7916`, **`RMSE 1.1379`**, `MAE 0.8648`) | `0` pos overlap across 10 buffered 5-aa blocks; motivates 3D/pLM agents |

### 11.2 Three Translational Breakthroughs Completing `Discovery-12`

1. **Orphan Hematologic Kinase Potency & Top-10 Enrichment (`btk_orphan_heme_potency`, Track #10):** Training on `2,000` pre-2022 `BTK` (`CHEMBL5251`, 296 papers) inhibitors and evaluating blind on `100` post-2021 compounds across 42 papers (`92%` novel Bemis–Murcko scaffolds, max ECFP4 `0.7500`, zero cross-benchmark overlap) yields crisp monotonic tier scaling: Dummy `0.0000` < Linear MW/Atom `0.3366` (`AUROC 0.6718`, `P@10 0.50`) < `flash_lite + Python` `0.3632` < **`pro + Python` `ρ = 0.4085`** (`AUROC 0.7299`, **`P@10 = 1.00`**—10/10 top-ranked compounds potent $\le 10\text{ nM}$).
2. **Clinical `hERG/KCNH2` Cardiotoxicity Liability Under Extreme Scaffold Novelty (`herg_cardiotox_liability`, Track #11):** Cardiac potassium-channel (`KCNH2`/`hERG`, `CHEMBL240`) blockade is a leading cause of late-stage kinase and orphan small-molecule attrition (`QT` prolongation / Torsades de Pointes). Using `2,000` training compounds ($\le 2021$) and `100` blind $\ge 2022$ compounds drawn from **100 distinct medicinal-chemistry papers** (`94%` novel Bemis–Murcko scaffolds, max ECFP4 `0.7397`, `58/100` blockers with $\text{IC}_{50} \le 10\ \mu\text{M}$), tier scaling is strictly monotonic: Dummy `ρ = 0.0000` (`AUROC 0.5000`, `RMSE 0.7556`) < Linear Ridge `0.1751` (`AUROC 0.5858`) < `flash_lite + Python` `0.2396` (`AUROC 0.6264`, `P@10 0.80`) < **`pro + Python` `ρ = 0.3048`** (`r = 0.2414`, `AUROC 0.6745`, `RMSE 0.7354`, `MAE 0.4781`, `P@10 0.80`). Despite clean monotonic ordering, `+0.6952` rank headroom remains—demonstrating why 3D channel-pore and pharmacophore-aware safety agents are essential.
3. **Continuous Quantitative Protein Function Beyond Binary Labels (`rare_dms_functional_holdout`, Track #12):** Built from live MaveDB (`urn:mavedb:00000054-a-1`, `CC0-1.0`) experimental Deep Mutational Scanning of human `PTEN` (`ORPHA:306498`, PTEN Hamartoma Tumor Syndrome), Track #12 holds out `200` blind variants across **`50` strictly unseen amino-acid positions arranged in `10` buffered 5-aa blocks** (`2,200` train variants across `290` positions, **`0` position overlap**). Under this spatial block-holdout regime, standard ML pipelines saturate near simple biophysical baselines: Dummy `ρ = 0.0000` (`AUROC 0.5000`, `RMSE 1.3576`), `flash_lite + Python` `ρ = 0.4069` (`r = 0.5096`, `AUROC 0.7887`, `RMSE 1.1911`), Linear Ridge Biophysical `ρ = 0.4072` (`r = 0.4924`, `AUROC 0.8024`, `RMSE 1.1885`), while **`pro + Python`** achieves the strongest quantitative rank correlation, Pearson correlation, and continuous calibration (**`ρ = 0.4189`**, **`r = 0.5472`**, `AUROC 0.7916`, **`RMSE 1.1379`**, `MAE 0.8648`). With `+0.5811` rank headroom remaining, Track #12 provides a direct, leakage-free experimental proving ground for protein language models (`ESM-2`, `EVE`, `AlphaMissense`-style structural priors) inside autonomous coding agents.

---

```bibtex
@techreport{rare_disease_atlas_2026_techreport,
  title       = {Beyond Static Medical MCQs: Post-Diagnosis Translational Reasoning, Structural Bio-Compute, Clinical Protocol Auditing, and Live Bio-Delta Forensics in Myelofibrosis and Cross-Orphan Rare Diseases},
  author      = {{Rare Disease Venture Atlas Consortium}},
  institution = {Rare Disease Venture Atlas},
  year        = {2026},
  month       = dec,
  number      = {RDVA-TR-2026-02},
  url         = {https://rare-disease-atlas.github.io/paper/},
  note        = {Discovery-12 Completion (v3.2 Addendum III): MyelofibrosisBench-v3.2/v2.0 (8 hidden-key MF tracks incl. hERG cardiotox + 14 forensics + 88+5 v2.0) and RareTxBench-v3.2/v2.0 (4 hidden-key cross-orphan tracks incl. BTK & MaveDB PTEN DMS + 154+10 v2.0) = 12 Real-Experimental Hidden-Key Tracks; CC-BY-4.0 / MIT}
}
```
