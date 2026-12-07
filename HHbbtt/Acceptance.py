import matplotlib.pyplot as plt
import mplhep as hep
plt.style.use(hep.style.CMS)

from Utils import *

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Arguments for Acceptance.py')
    parser.add_argument('--in-dir', type=str, default='./LaunchReprocessing/DeepTau/HLTMenu', help='Input directory to step2 rot files with HLT menu.')
    parser.add_argument('--max-files', type=int, default=None, help='Maximum number of files to process.')
    parser.add_argument('--skip-histos', action='store_true', required=False, help='Skip histogram creation.')
    parser.add_argument('--histo-dir', default='Dataframes', help='Output directory for the merged dataframe and histograms.')
    parser.add_argument('--plots-dir', default='Plots_Acceptance', help='Output directory for the plots.')
    parser.add_argument('--tau-hlt-trig', type=str, choices=['DeepTau', 'ParT'], default='DeepTau', help='Tau reconstruction strateggy (default: %(default)s).')
    parser.add_argument('--ratio-plot', action='store_true', help='Add ratio plot in the bottom pannel.')
    args = parser.parse_args()

    tau_hlt_trig = args.tau_hlt_trig
    script_dir = os.path.dirname(os.path.abspath(__file__))
    histo_dir = script_dir + "/Output/" + args.histo_dir
    os.makedirs(histo_dir, exist_ok=True)
    print(f"[INFO] Output directory for the merged dataframe and histograms: {histo_dir}")

    ##############################################################
    # Prepare the merged dataframe from NGT and HLT input files
    ##############################################################

    path_df = f"{histo_dir}/df_hlt.root"

    base_dir_hlt = args.in_dir
    print(f"[INFO] Reading HLT root files from {base_dir_hlt}")
    df = merge_hlt(base_dir_hlt, path_df, args)

    # # DEBUG
    # print("Available branches: ")
    # for branch in df.GetColumnNames():
    #     print(branch)

    if not args.skip_histos:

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
        L1_seeds = ["L1_pSingleEGEle51_final", "L1_pSingleTkEle36_final", "L1_pSingleIsoTkEle28_final", "L1_pPuppiTauTkIsoEle45_22_final"]
        HLT_paths = ["HLT_Ele32_WPTight_L1Seeded", "HLT_Ele30_WPTight_L1Seeded_LooseDeepTauPFTauHPS30_eta2p1_CrossL1"]
        df_etau = df_etau.Define("pass_L1", "{}".format(" || ".join(L1_seeds)))
        df_etau = df_etau.Define("pass_HLT", "{}".format(" || ".join(HLT_paths)))

        # MUTAU
        df_mutau = df.Filter("ch_mutau")
        df_mutau = FindGenFinalState(df_mutau, "mutau")
        L1_seeds = ["L1_pSingleTkMuon22_final", "L1_pPuppiTauTkMuon42_18_final"]
        HLT_paths = ["HLT_IsoMu24_FromL1TkMuon", "HLT_IsoMu20_eta2p1_LooseDeepTauPFTauHPS27_eta2p1_CrossL1"]
        df_mutau = df_mutau.Define("pass_L1", "{}".format(" || ".join(L1_seeds)))
        df_mutau = df_mutau.Define("pass_HLT", "{}".format(" || ".join(HLT_paths)))
        
        # TAUTAU
        df_tautau = df.Filter("ch_tautau")
        df_tautau = FindGenFinalState(df_tautau, "tautau")
        L1_seeds = ["L1_pDoublePuppiTau52_52_final"]
        HLT_paths = ["HLT_DoubleMediumDeepTauPFTauHPS35_eta2p1"] if tau_hlt_trig == "DeepTau" else ["HLT_DoubleMediumPFPuppiParTTauh30_eta2p1"]
        df_tautau = df_tautau.Define("pass_L1", "{}".format(" || ".join(L1_seeds)))
        df_tautau = df_tautau.Define("pass_HLT", "{}".format(" || ".join(HLT_paths)))

    ##############################################################
    # Prepare plotting variables
    ##############################################################

    variables_dict = {
        "mass": ["mass [GeV]", r"Mass [GeV]", 40, 200, 1000],
        "pt": ["p_{T} [GeV]", r"$p_{T}$ [GeV]", 40, 0, 400],
        "eta": ["#eta", r"$\eta$", 50, -5, 5],
        "phi": ["#phi", r"$\phi$", 50, -3.14, 3.14]
    }

    common_obj_labels = {
        "HH": "Generated HH",
        "Hbb": r"Generated $H_{bb}$",
        "Htt": r"Generated $H_{\tau\tau}$",
        "bjet1": r"Generated $b-jet_1$",
        "bjet2": r"Generated $b-jet_2$",
    }

    channel_obj_labels = {
        "etau": {"ele": r"Generated $e$", "vistau": r"Generated $\tau_{h}$"},
        "mutau": {"muon": r"Generated $\mu$", "vistau": r"Generated $\tau_{h}$"},
        "tautau": {"vistau1": r"Generated $\tau_{h,1}$","vistau2": r"Generated $\tau_{h,2}$"},
    }

    obj_with_mass = ["HH"]

    selection_dict = {
        'All': {
            'def': "true",
            'label': "All generated events",      'color': "#9c9ca1", 'hist': "step", 'alpha': 1.0,   'zorder': 1,    },
        'PassL1': {
            'def': "pass_L1",
            'label': "Channel-specific L1 seeds",   'color': "#5790fc", 'hist': "fill", 'alpha': 0.3,   'zorder': 3,    },
        'PassHLT': {
            'def': "pass_HLT",
            'label': "Channel-specific HLT paths",  'color': "#009900", 'hist': "fill", 'alpha': 0.3,   'zorder': 4,    },
        'PassNGT': {
            'def': "pass_NGT",
            'label': "NGT scouting stream (any L1 seed)",  'color': "#7a21dd", 'hist': "fill", 'alpha': 0.3,   'zorder': 2,    },
    }

    if not args.skip_histos:

        ##############################################################
        # Save histograms to root file
        ##############################################################

        print(f"[INFO] Saving histograms to {histo_dir}/histos_acceptance_{tau_hlt_trig}.root")
        histos_file = ROOT.TFile(f"{histo_dir}/histos_acceptance_{tau_hlt_trig}.root", "RECREATE")

        for df_ch, channel in zip( [df_etau, df_mutau, df_tautau],
                                   ["etau", "mutau", "tautau"]):

            channel_dir = histos_file.mkdir(f"Ch_{channel}")

            for sel_name in selection_dict.keys():

                # Create subdirectory (mkdir with a path works from the file root)
                histo_subdir = channel_dir.mkdir(f"{sel_name}")

                histos = {}
                for var, (label_root, label_latex, bins, min_val, max_val) in variables_dict.items():
                    obj_labels = {**common_obj_labels, **channel_obj_labels[channel]}
                    objects = obj_labels.keys() if var != "mass" else [o for o in obj_labels if o in obj_with_mass]
                    for obj in objects:
                        histos[f"{obj}_{var}"] = df_ch.Filter(selection_dict[sel_name]['def']).Histo1D((f"{obj}_{var}", f"{obj}_{var};{obj_labels[obj]} {label_root};Events", bins, min_val, max_val), f"{obj}_{var}")

                for name, histo in sorted(histos.items()):
                    histo_subdir.WriteObject(histo.GetValue(), name)
                    # print(f"[DEBUG] Saved histogram: {name}")

        histos_file.Close()

    ##############################################################
    # Plot histograms
    ##############################################################

    plots_dir = script_dir + "/Output/" + args.plots_dir + "_" + tau_hlt_trig
    os.makedirs(plots_dir, exist_ok=True)
    print(f"[INFO] Output directory for plots: {plots_dir}")

    # Open root file with histograms
    histos_file = ROOT.TFile(f"{histo_dir}/histos_acceptance_{tau_hlt_trig}.root", "READ")

    for channel, ch_title in zip(   ["etau", "mutau", "tautau"],
                                    [r"$\tau_{e}\tau_{h}$", r"$\tau_{\mu}\tau_{h}$", r"$\tau_{h}\tau_{h}$"]):

        plots_dir_ch = plots_dir + "/" + channel
        os.makedirs(plots_dir_ch, exist_ok=True)

        for var, (label_root, label_latex, bins, min_val, max_val) in variables_dict.items():
            obj_labels = {**common_obj_labels, **channel_obj_labels[channel]}
            objects = obj_labels.keys() if var != "mass" else [o for o in obj_labels if o in obj_with_mass]

            for i, obj in enumerate(objects):

                if args.ratio_plot:
                    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 12),  sharex=True, gridspec_kw={"height_ratios": [0.8, 0.2], "hspace": 0.05})
                    ax2.set_xlabel(f"{obj_labels[obj]} {label_latex}")
                else:
                    fig, ax1 = plt.subplots(1, figsize=(10,10))
                    ax1.set_xlabel(f"{obj_labels[obj]} {label_latex}")

                hep.cms.label("Preliminary", data=False, ax=ax1, rlabel=r"$HH \rightarrow bb\tau\tau$ (200 PU)", fontsize=22)

                edges = np.linspace(min_val, max_val, bins + 1)
                den = max_count = 0
                ref_contents = ref_errors = None

                for i_sel, sel_name in enumerate(selection_dict.keys()):
                    
                    hist = histos_file.Get(f"Ch_{channel}/{sel_name}/{obj}_{var}")
                    if not hist:
                        print(f"[WARNING] Histogram Ch_{channel}/{sel_name}/{obj}_{var} not found, skipping.")
                        continue

                    centers, contents, errors = hist_to_numpy(hist)

                    if i_sel == 0: 
                        den = hist.GetEntries()
                        max_count = np.max(contents)
                        frac_label = ""
                        ref_contents = contents.copy()
                        ref_errors = errors.copy()
                    else:
                        frac = hist.GetEntries() / den * 100
                        frac_err = np.sqrt(hist.GetEntries()) / den * 100
                        frac_label = rf": $({frac:.1f}\pm{frac_err:.1f})\%$"

                    if selection_dict[sel_name]['hist'] == 'fill':
                        hep.histplot(contents, edges, ax=ax1, color=selection_dict[sel_name]['color'], histtype=selection_dict[sel_name]['hist'], alpha=selection_dict[sel_name]['alpha'], zorder=selection_dict[sel_name]['zorder'])
                    hep.histplot(contents, edges, ax=ax1, color=selection_dict[sel_name]['color'], histtype='step', zorder=selection_dict[sel_name]['zorder'])
                    ax1.errorbar(centers, contents, yerr=errors, fmt="o", markersize=3, capsize=2, color=selection_dict[sel_name]['color'], zorder=selection_dict[sel_name]['zorder'], label=f"{selection_dict[sel_name]['label']} {frac_label}")

                    if args.ratio_plot:

                        ratio = np.full_like(contents, np.nan, dtype=float)
                        ratio_err = np.full_like(contents, np.nan, dtype=float)
                        mask = ref_contents > 5
                        ratio[mask] = contents[mask] / ref_contents[mask]

                        if i_sel != 0:
                            ratio_err[mask] = np.sqrt(np.clip(ratio[mask] * (1 - ratio[mask]), 0, None) / ref_contents[mask])
                            ax2.errorbar(centers[mask], ratio[mask], yerr=ratio_err[mask], fmt="o--", markersize=3, capsize=2, elinewidth=1, color=selection_dict[sel_name]['color'])

                ax1.set_ylabel("Events")
                ax1.legend(frameon=False, loc="upper left", title=f"Channel {ch_title}", title_fontsize=18, fontsize=18, alignment="left")
                ax1.set_xlim(min_val, max_val)
                ax1.set_ylim(0,1.45*max_count)
                ax1.grid(True, alpha=0.75, linestyle="dashdot", linewidth=0.75)
                ax1.tick_params(axis='both', labelsize=18)

                if args.ratio_plot:
                    ax2.set_yticks([0.00, 0.50, 1.00])
                    ax2.set_ylabel("Acceptance")
                    ax2.set_ylim(-0.1, 1.1)
                    ax2.grid(True, alpha=0.75, linestyle="dashdot", linewidth=0.75)
                    ax2.tick_params(axis='both', labelsize=18)

                # fig.tight_layout()
                fig.align_ylabels()

                out_path = f"{plots_dir_ch}/{obj}_{var}"
                print(f"[INFO] Saving plot: {out_path}")
                fig.savefig(out_path + ".png", dpi=150)
                fig.savefig(out_path + ".pdf", dpi=150)
                plt.close(fig)

    histos_file.Close()
