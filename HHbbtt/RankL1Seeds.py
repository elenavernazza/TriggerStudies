import matplotlib.pyplot as plt
import mplhep as hep
plt.style.use(hep.style.CMS)

from Utils import *

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Arguments for AcceptanceAlternativeL1seeds.py')
    parser.add_argument('--in-dir', type=str, default='./LaunchReprocessing/DeepTau/HLTMenu', help='Input directory to step2 rot files with HLT menu.')
    parser.add_argument('--max-files', type=int, default=None, help='Maximum number of files to process.')
    args = parser.parse_args()

    ##############################################################
    # Prepare the merged dataframe
    ##############################################################

    base_dir_hlt = args.in_dir
    print(f"[INFO] Reading HLT root files from {base_dir_hlt}")
    df = merge_hlt(base_dir_hlt, None, args)

    # DEBUG
    print("Available branches: ")
    for branch in df.GetColumnNames():
        print(branch)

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

    # Acceptance of NGT Scouting (OR of all L1 seeds)
    all_L1_seeds = [str(c) for c in df.GetColumnNames() if ((str(c).startswith("L1_")) and (not str(c).endswith("_pHLT")))]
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

    for ch, df in zip(['etau', 'mutau', 'tautau'], [df_etau, df_mutau, df_tautau]):

        total_events = df.Count().GetValue()
        seed_efficiencies = []
        for l1_seed in all_L1_seeds:
            eff_count = (df.Filter(l1_seed).Count().GetValue())
            efficiency = eff_count / total_events
            seed_efficiencies.append({
                "seed": l1_seed,
                "events": eff_count,
                "efficiency": efficiency
            })

        # Sort by decreasing individual efficiency
        seed_efficiencies.sort(key=lambda x: x["efficiency"], reverse=True)

        # Print ranking
        print(f'\n\n ############ Channel: {ch}')
        for i, seed in enumerate(seed_efficiencies, 1):
            print(f"{i:3d}. {seed['seed']:<50} "
                f"Events = {seed['events']:<8} "
                f"Efficiency = {seed['efficiency']:.4%}")

