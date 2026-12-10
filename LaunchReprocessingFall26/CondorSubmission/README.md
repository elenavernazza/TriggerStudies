# Prod_CMSSW_20_1_0_pre6

In a clean environment, create a folder that will contain the CMSSW version with your own configuration.

1. Get the CMSSW release where your developments are available:
```
mkdir Prod_CMSSW_20_1_0_pre6
cd Prod_CMSSW_20_1_0_pre6
cmsrel CMSSW_20_1_0_pre6
cd CMSSW_20_1_0_pre6/src && cmsenv && git cms-init
```
2. Add your developments and compile:
```
scram b -j
```
3. Copy the list of input files inside the $CMSSW_BASE/src folder:
```
cp <path_to>/GluGluToHHTo2B2Tau_node_cHHH1_TuneCP5_14TeV-madgraph-pythia8.txt .
```
4. Compress:
```
cd ../../
tar -czvf Prod_CMSSW_20_1_0_pre6.tgz CMSSW_20_1_0_pre6
```

## HLTMenu

```
cd LaunchReprocessingFall26/CondorSubmission/HLTMenu
condor_submit submit.jdl
```

## NGTMenu_ParT_FullTracking

```
cd LaunchReprocessingFall26/CondorSubmission/NGTMenu_ParT_FullTracking
condor_submit submit.jdl
```
