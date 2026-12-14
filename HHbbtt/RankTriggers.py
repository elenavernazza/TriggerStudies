import matplotlib.pyplot as plt
import mplhep as hep
plt.style.use(hep.style.CMS)

from Utils import *

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Arguments for RankTriggers.py')
    parser.add_argument('--in-dir', type=str, default='./LaunchReprocessing/DeepTau/HLTMenu', help='Input directory to step2 rot files with HLT menu.')
    parser.add_argument('--trigger', type=str, choices=['HLT', 'L1'], default='L1', help='Rank either L1 seeds or HLT paths')
    parser.add_argument('--max-files', type=int, default=None, help='Maximum number of files to process.')
    parser.add_argument('--version', type=str, default='Fall26', help='Suffix for Output directory to specify version of samples.')
    args = parser.parse_args()

    script_dir = os.path.dirname(os.path.abspath(__file__))
    out_dir = script_dir + f"/Output{args.version}/"
    os.makedirs(out_dir, exist_ok=True)
    print(f"[INFO] Output directory: {out_dir}")

    if args.trigger == "L1":
        out_file = f"{out_dir}/L1SeedRanking.txt"
    
    if args.trigger == "HLT":
        out_file = f"{out_dir}/HLTPathRanking.txt"

    ##############################################################
    # Prepare dataframe
    ##############################################################

    base_dir_hlt = args.in_dir
    print(f"[INFO] Reading HLT root files from {base_dir_hlt}")
    df = merge_hlt(base_dir_hlt, args.max_files)

    # # DEBUG
    # print("Available branches: ")
    # for branch in df.GetColumnNames():
    #     print(branch)
    
    ##############################################################
    # Define gen-level variables for the analysis
    ##############################################################

    df = FindHHGenObjects(df)

    # # DEBUG
    # df.Display(["b1_eta", "b1_phi", "b1_pt", "bjet1_idx", "bjet1_partFlav"], 50).Print()
    # df.Display(["b2_eta", "b2_phi", "b2_pt", "bjet2_idx", "bjet2_partFlav"], 50).Print()

    # # DEBUG
    # df = df.Define("has_two_bjets", "(bjet1_idx != -1) && (bjet2_idx != -1) && (bjet1_idx != bjet2_idx)")
    # print(f"[INFO] Total entries after filtering for events with two b-jets (pT > 10 GeV): {df.Filter("has_two_bjets").Count().GetValue()}")

    all_HLT_paths = [str(c) for c in df.GetColumnNames() if ((str(c).startswith("HLT_")) and (not str(c).endswith("_pHLT")))]
    all_L1_seeds = [str(c) for c in df.GetColumnNames() if ((str(c).startswith("L1_")) and (not str(c).endswith("_pHLT")))]

    # Acceptance of NGT Scouting (OR of all L1 seeds)
    df = df.Define("pass_NGT", "{}".format(" || ".join(all_L1_seeds)))

    ##############################################################
    # Define channels
    ##############################################################

    df = FindHHChannels(df)

    # ETAU
    df_etau = df.Filter("ch_etau")
    df_etau = FindGenFinalState(df_etau, "etau")

    # MUTAU
    df_mutau = df.Filter("ch_mutau")
    df_mutau = FindGenFinalState(df_mutau, "mutau")

    # TAUTAU
    df_tautau = df.Filter("ch_tautau")
    df_tautau = FindGenFinalState(df_tautau, "tautau")

    ##############################################################
    # Rank L1 Trigger seeds by Efficiency
    ##############################################################

    if args.trigger == "L1":
        all_filters = all_L1_seeds + ["pass_NGT"]

    if args.trigger == "HLT":
        all_filters = all_HLT_paths

    with open(f"{out_file}", "w") as out:

        title = f'# Total number of events in {args.in_dir}: {df.Count().GetValue()} ev'
        print(title)
        print(title, file=out)

        for ch, df in zip(['etau', 'mutau', 'tautau'], [df_etau, df_mutau, df_tautau]):

            total_events = df.Count().GetValue()
            seed_efficiencies = []
            for l1_seed in all_filters:
                eff_count = (df.Filter(l1_seed).Count().GetValue())
                efficiency = eff_count / total_events
                # 95% Clopper-Pearson interval
                lo = ROOT.TEfficiency.ClopperPearson(total_events, eff_count, 0.95, False)
                hi = ROOT.TEfficiency.ClopperPearson(total_events, eff_count, 0.95, True)
                seed_efficiencies.append({
                    "seed": l1_seed,
                    "events": eff_count,
                    "efficiency": efficiency,
                    "err_up": hi - efficiency,
                    "err_down": efficiency - lo,
                })


            # Sort by decreasing individual efficiency
            seed_efficiencies.sort(key=lambda x: x["efficiency"], reverse=True)

            # Print ranking
            title = f'\n\n ############ Channel: {ch} ({total_events} ev)'
            print(title)
            print(title, file=out)

            for i, seed in enumerate(seed_efficiencies, 1):
                line = (f"{i:3d}. {seed['seed']:<80} Efficiency = {seed['efficiency']:.1%} +{seed['err_up']:.1%} -{seed['err_down']:.1%}")
                print(line)
                print(line, file=out)

