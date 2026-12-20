import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from pathlib import Path

plt.rcParams.update(
    {
        "text.usetex": True,
        "font.family": "serif",
        "font.serif": ["Computer Modern Roman"],
        "figure.figsize": (7.5, 6.5),
        "figure.dpi": 300,
        "font.size": 15,
        "axes.labelsize": 18,
        "axes.titlesize": 18,
        "xtick.labelsize": 15,
        "ytick.labelsize": 15,
        "legend.fontsize": 12,
        "axes.linewidth": 2.0,
        "xtick.major.width": 2.0,
        "ytick.major.width": 2.0,
        "xtick.minor.width": 1.5,
        "ytick.minor.width": 1.5,
        "xtick.major.size": 7.0,
        "ytick.major.size": 7.0,
        "xtick.minor.size": 4.0,
        "ytick.minor.size": 4.0,
        "xtick.minor.visible": True,
        "ytick.minor.visible": True,
        "xtick.direction": "in",
        "ytick.direction": "in",
        "xtick.top": True,
        "ytick.right": True,
        "axes.formatter.limits": [-2, 3],
        "axes.formatter.use_mathtext": True,
        "grid.linestyle": ":",
        "grid.linewidth": 0.6,
        "grid.alpha": 0.7,
        "grid.color": "gray",
        "lines.linewidth": 2.5,
        "legend.handlelength": 2.0,
        "legend.labelspacing": 0.05,
        "legend.borderaxespad": 0.1,
    }
)


#dados

base_dir = Path(__file__).resolve().parent.parent

data_file = base_dir / "processed_data" / "df_multiplicidade.pkl"
figures_dir = base_dir / "Figures" / "Article_figs" / "KNO"

df = pd.read_pickle(data_file)

df["eta"] = pd.to_numeric(df["corte_eta"], errors="coerce").replace(0, 0.5)


#configuraçoes

ecms = [5020, 9620, 13000]
    
dinamicas = ["Hard", "Soft"]

observaveis = ["cFinalPartonLevel", "charmTotal", "Dmeson"]

pt_cuts = ["pt_gt_0GeV", "pt_gt_5GeV", "pt_gt_10GeV"]

obs_labels = {
    "cFinalPartonLevel": r"Charm ($\mathrm{c}$)",
    "charmTotal": r"Total Charm ($\mathrm{c}+\bar{\mathrm{c}}$)",
    "Dmeson": r"D Mesons ($D^0, D^\pm, D_s$)",
}

pt_labels = {
    "pt_gt_0GeV": r"$p_{\mathrm{T}} > 0\;\mathrm{GeV}/c$",
    "pt_gt_5GeV": r"$p_{\mathrm{T}} > 5\;\mathrm{GeV}/c$",
    "pt_gt_10GeV": r"$p_{\mathrm{T}} > 10\;\mathrm{GeV}/c$",
}

sistema_labels = {
    "pp": r"$\mathrm{pp}$",
    "pO": r"$\mathrm{pO}$",
    "pPb": r"$\mathrm{pPb}$",
}

N_labels = {
    "cFinalPartonLevel": r"N_{\mathrm{c}}",
    "charmTotal": r"N_{\mathrm{c}+\bar{\mathrm{c}}}",
    "Dmeson": r"N_{\mathrm{D}}",
}


cores_ecm = {
    5020: "#1f77b4",
    9620: "#ff7f0e",
    13000: "#9467bd",
}

styles_ecm = {
    5020: "-",
    9620: "--",
    13000: "-.",
}

markers_ecm = {
    5020: "o",
    9620: "s",
    13000: "^",
}

fatores_m = {
    0.5: 0,
    1.0: 2,
    2.0: 4,
    3.0: 6,
    4.0: 8,
    5.0: 10,
}

#cáculos e plot

for dinamica in dinamicas:
    for observavel in observaveis:
        for pt_cut in pt_cuts:

            output_dir = figures_dir / dinamica / observavel / pt_cut
            output_dir.mkdir(parents=True, exist_ok=True)

            N_label = N_labels[observavel]

            for sistema, sistema_label in sistema_labels.items():

                sub_df = df[
                    (df["dinamica"] == dinamica)
                    & (df["observavel"] == observavel)
                    & (df["pt_cut"] == pt_cut)
                    & (df["sistema"] == sistema)
                ]

                fig, ax = plt.subplots()

                max_x_global = 0.0
                global_ymin = np.inf
                global_ymax = 0.0
                ecms_plotados = set()

                for corte, m in fatores_m.items():

                    ultimo_ponto = None

                    for ecm in ecms:

                        gp = sub_df[
                            (sub_df["eta"] == corte)
                            & (sub_df["ecm"] == ecm)
                        ].sort_values("N")

                        N = gp["N"].astype(float)
                        P_N = gp["P_N"].astype(float)

                        N_mean = np.sum(N * P_N)

                        z = N / N_mean
                        psi = N_mean * P_N


                        y = psi * 10.0**m

                        xp, yp = z.to_numpy(), y.to_numpy()

                        valid = yp > 0
                        xp, yp = xp[valid], yp[valid]

                        # ax.plot(
                        #     xp,
                        #     yp,
                        #     color=cores_ecm[ecm],
                        #     linestyle=styles_ecm[ecm],
                        #     marker=markers_ecm[ecm],
                        #     markersize=3.5,
                        #     alpha=0.9,
                        # )
                        
                        ax.step(
                            xp,
                            yp,
                            where="mid",
                            color=cores_ecm[ecm],
                            linestyle=styles_ecm[ecm],
                            alpha=0.9,
                        )
                        
                        
                        max_x_global = max(max_x_global, xp[-1])
                        global_ymin = min(global_ymin, yp.min())
                        global_ymax = max(global_ymax, yp.max())

                        ecms_plotados.add(ecm)

                        if ultimo_ponto is None or xp[-1] > ultimo_ponto[0]:
                            ultimo_ponto = (xp[-1], yp[-1])

                    if ultimo_ponto is not None:

                        ax.annotate(
                            rf"$|\eta| < {corte:.1f},\ m={m}$",
                            xy=ultimo_ponto,
                            xytext=(7, 0),
                            textcoords="offset points",
                            fontsize=12,
                            color="black",
                            va="center",
                            ha="left",
                        )

                if not ecms_plotados:
                    plt.close(fig)
                    continue


                # legend_elements = [
                #     Line2D(
                #         [0],
                #         [0],
                #         color=cores_ecm[ecm],
                #         linestyle=styles_ecm[ecm],
                #         marker=markers_ecm[ecm],
                #         markersize=3.5,
                #         label=rf"${ecm / 1000:.2f}\;\mathrm{{TeV}}$",
                #     )
                #     for ecm in ecms
                #     if ecm in ecms_plotados
                # ]

                # ax.legend(
                #     handles=legend_elements,
                #     title=r"$\sqrt{s_{\mathrm{NN}}}$",
                #     loc="upper right",
                #     bbox_to_anchor=(0.97, 0.92),
                #     frameon=False,
                # )

                # ax.text(
                #     0.97,
                #     0.97,
                #     f"{sistema_label} collision",
                #     transform=ax.transAxes,
                #     ha="right",
                #     va="top",
                #     fontsize=16,
                # )
                
                
                legend_elements = [
                    Line2D(
                        [], [],
                        linestyle="none",
                        label="PYTHIA 8 / Angantyr",
                    ),
                    Line2D(
                        [], [],
                        linestyle="none",
                        label=rf"{sistema_label} collision $\vert$ {dinamica}",
                    ),
                    Line2D(
                        [], [],
                        linestyle="none",
                        label=rf"{obs_labels[observavel]} $\vert$ {pt_labels[pt_cut]}",
                    ),
                ]

                legend_elements += [
                    Line2D(
                        [0],
                        [0],
                        color=cores_ecm[ecm],
                        linestyle=styles_ecm[ecm],
                        marker=markers_ecm[ecm],
                        linewidth=2.5,
                        markersize=4,
                        label=rf"$\sqrt{{s_{{\mathrm{{NN}}}}}} = {ecm/1000:.2f}\;\mathrm{{TeV}}$",
                    )
                    for ecm in ecms
                ]

                legend = ax.legend(
                    handles=legend_elements,
                    loc="upper right",
                    bbox_to_anchor=(0.975, 0.975),
                    frameon=False,
                    fontsize=13,
                    labelspacing=0.6,
                    handlelength=2.5,
                    handletextpad=0.5,
                    alignment="right",
                    markerfirst=False,
                    ncol=1,
                )

                # Remove o espaço reservado aos marcadores nas informações textuais
                coluna = legend._legend_handle_box.get_children()[0]

                for item in coluna.get_children()[:3]:
                    item.get_children()[-1].width = 0
                    item.sep = 0

                ax.set_yscale("log")

                ax.set_xlabel(
                    rf"$z = {N_label}/\langle {N_label}\rangle$"
                )

                ax.set_ylabel(
                    rf"$\psi(z)\times 10^m = "
                    rf"\langle {N_label}\rangle P({N_label})\times 10^m$"
                )

                ax.set_xlim(0, max_x_global * 1.55)
                ax.set_ylim(global_ymin * 0.1, global_ymax * 10000)

                ax.minorticks_on()
                ax.grid(linestyle=":", linewidth=0.6, alpha=0.7)


                output_path = (
                    output_dir / f"KNO_vs_z_{sistema}_diff_eta_ecm.pdf"
                )

                fig.savefig(
                    output_path,
                    dpi=300,
                    bbox_inches="tight",
                )

                plt.close(fig)

                print(f"Saved: {dinamica}/{observavel}/{pt_cut}/{sistema}")