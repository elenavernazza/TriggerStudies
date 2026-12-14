# TriggerStudies

## $HH \rightarrow bb\tau\tau$ trigger studies

### 1. Set-up the environment
```
cmsrel CMSSW_20_1_0_pre6
cd CMSSW_20_1_0_pre6/src
cmsenv
git cms-init
scram b -j
```
Install the repository:
```
git clone git@github.com:elenavernazza/TriggerStudies.git
```

### 2. Re-process the Fall26 MC samples to produce the NanoAOD L1+HLT
Follow the instructions under [LaunchReprocessingFall26](LaunchReprocessingFall26/CondorSubmission/README.md)

### 3. Rank the best L1 seeds and HLT paths
```
python3 RankTriggers.py --in-dir <path_to>/HLTMenu/OutNano --trigger L1
python3 RankTriggers.py --in-dir <path_to>/HLTMenu/OutNano --trigger HLT
```

<!-- 
### 4. Run the trigger acceptance comparison
```
cd ..
python3 Acceptance.py \
 --histo-dir Dataframes \
 --plots-dir Plots_Acceptance \
 --in-dir <path_to>/HLTMenu/OutNano \
 --tau-hlt-trig DeepTau
python3 Acceptance.py \
 --histo-dir Dataframes \
 --plots-dir Plots_Acceptance \
 --in-dir <path_to>/HLTMenu/OutNano \
 --tau-hlt-trig ParT
```

### 4. Run the trigger reconstruction efficiency comparison
```
python3 ReconstructionEfficiency.py \
 --tau-reco DeepTau --in-dir <path_to>/NGTMenu_DeepTau_FullTracking/OutNano/ \
 --histo-dir Dataframes_FullTracking \
 --plots-dir Plots_RecoEff_FullTracking # --skip-histos --ratio-plot
python3 ReconstructionEfficiency.py \
 --tau-reco DeepTau --in-dir <path_to>/NGTMenu_DeepTau_PixelTracking/OutNano/ \
 --histo-dir Dataframes_PixelTracking \
 --plots-dir Plots_RecoEff_PixelTracking  # --skip-histos --ratio-plot
python3 ReconstructionEfficiency.py \
 --tau-reco ParT --in-dir <path_to>/NGTMenu_ParT_FullTracking/OutNano/ \
 --histo-dir Dataframes_FullTracking \
 --plots-dir Plots_RecoEff_FullTracking  # --skip-histos --ratio-plot
python3 ReconstructionEfficiency.py \
 --tau-reco ParT --in-dir <path_to>/NGTMenu_ParT_PixelTracking/OutNano/ \
 --histo-dir Dataframes_PixelTracking \
 --plots-dir Plots_RecoEff_PixelTracking  # --skip-histos --ratio-plot
```

### 5. Plot the ROC curves -->
