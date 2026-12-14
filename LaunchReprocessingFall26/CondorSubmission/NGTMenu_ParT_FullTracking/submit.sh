#!/bin/bash
OUTPUTDIR="/eos/user/e/evernazz/NanoProdHHbbtt/Fall26/NGTMenu_ParT_FullTracking/OutNano"
SAMPLE_FILE="GluGluToHHTo2B2Tau_node_cHHH1_TuneCP5_14TeV-madgraph-pythia8.txt"
mkdir -p $OUTPUTDIR
ls -altr
sleep 5
echo "Starting job on " $(date)                    # Date/time of start of job
echo "Running on: $(uname -a)"                     # Condor job is running on this node
echo "System software: $(cat /etc/redhat-release)" # Operating System on the node
export SCRAM_ARCH=el9_amd64_gcc13
source /cvmfs/cms.cern.ch/cmsset_default.sh
sleep 5
echo "Start preparing environment!"
tar -xvf Prod_CMSSW_20_1_0_pre6.tgz # decompress CMSSW tarball
ls -altr
cd CMSSW_20_1_0_pre6/src
scram b ProjectRename       # Set project directory
eval $(scramv1 runtime -sh) # Equivalent to cmsenv
line_number=$(($2 + 1))     # $2 == process number
inputFile=$(sed -n "${line_number}p" $SAMPLE_FILE)
echo "Input file is: $inputFile"
echo "Starting processing"

cmsDriver.py step2 --processName=HLTX -n -1 \
    -s L1TrackTrigger,L1,L1P2GT:v0p0_2026,HLT:@relvalRun4_scouting,VALIDATION:@hltValidation,NANO:@NGTScoutingVal+@Phase2L1DPG \
    --procModifiers nano_l1_hlt \
    --conditions auto:phase2_realistic_T35 \
    --inputCommands='keep *, drop *_hlt*_*_HLT' \
    --datatier NANOAODSIM \
    --eventcontent NANOAODSIM \
    --geometry ExtendedRun4D128 --era Phase2C26I13M9 \
    --customise HLTrigger/Configuration/customizeHLTforCMSSW.customizeHLTforL1P2GTv0p0_2026,SLHCUpgradeSimulations/Configuration/aging.customise_aging_1000,Configuration/DataProcessing/Utils.addMonitoring,L1Trigger/Configuration/customisePhase2TTOn110.customisePhase2TTOn110 \
    --customise_commands='process.hltTriggerObjP4Table.triggerEvent=cms.InputTag("hltTriggerSummaryAOD","","@currentProcess"); process.l1tSC8PFL1PuppiEmulator.doMass = cms.bool(True); process.l1tSC8PFL1PuppiCorrectedEmulator.doMass = cms.bool(True); process.dstValidationNanoFlavour.remove(process.NanoHGCalTables); process.dstValidationNanoFlavour.remove(process.NanoValTables)' \
    --filein $inputFile --fileout file:step2.root --python_filename rerun_L1_HLT_NANO_cfg.py \
    --no_exec

cmsRun -n 10 rerun_L1_HLT_NANO_cfg.py

echo "Begin File Transfer!"
ls -altr
xrdcp step2.root root://eosuser.cern.ch/$OUTPUTDIR/step2_$2.root