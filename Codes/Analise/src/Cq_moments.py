from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


#configurações
base_dir = Path(__file__).resolve().parent.parent
data_file = base_dir / "processed_data" / "df_multiplicidade.pkl"
figures_dir = base_dir / "Figures" / "Article_figs" / "Cq_moments"

ecms = [5020, 9620, 13000]  
ecm_ref = 5020 # energia de referência para verificar constância de C_q em função da energia
q_values = [2, 3, 4, 5] 
cortes_eta = [0.5, 1, 2, 3, 4, 5]

sistemas = ["pp", "pO", "pPb"] 
dinamicas = ["Hard", "Soft"]
pt_cuts = {"pt_gt_0GeV": 0, "pt_gt_5GeV": 5, "pt_gt_10GeV": 10}
observaveis = {
    "cFinalPartonLevel": (r"Charm ($\mathrm{c}$)", r"N_{\mathrm{c}}"),
    "charmTotal": (r"Total Charm ($\mathrm{c}+\bar{\mathrm{c}}$)", r"N_{\mathrm{c}+\bar{\mathrm{c}}}"),
    "Dmeson": (r"D Mesons ($D^0, D^\pm, D_s$)", r"N_{\mathrm{D}}"),
}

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

estilos = ["o-", "s--", "^-.", "D:"]
cores = ["#1f77b4", "#ff7f0e", "#9467bd", "#238443"]
ticks = np.array(ecms) / 1000
margem = 0.05 * np.ptp(ticks)

colunas = ["sistema", "dinamica", "observavel", "pt_cut", "eta"]


# Dados
df = pd.read_pickle(data_file)

df["eta"] = pd.to_numeric(df["corte_eta"], errors="coerce").replace(0, 0.5)

df = df[
    df["sistema"].isin(sistemas)
    & df["dinamica"].isin(dinamicas)
    & df["observavel"].isin(observaveis)
    & df["pt_cut"].isin(pt_cuts)
    & df["eta"].isin(cortes_eta)
    & df["ecm"].isin(ecms)
]

#cálculo
for selecao, grupo in df.groupby(colunas): # selecao = ("pp", "Soft", "Dmeson", "pt_gt_0GeV", 0.5)   
                                           # grupo = DataFrame com 297 linhas (99 para cada energia).
                                           
    sistema, dinamica, observavel, pt_cut, eta = selecao
    obs, N_label = observaveis[observavel]
    momentos = {} # Chave principal = ecm, chave secundária = q, valor = C_q

    for ecm, dados in grupo.groupby("ecm"): # ecm = 5020, 9620, 13000
                                            # dados = DataFrame com 99 linhas (N e P(N) para N de 1 a 99)
                                            
        N = dados["N"].to_numpy(dtype=float)
        P_N = dados["P_N"].to_numpy(dtype=float)

        N_mean = np.sum(N * P_N)

        momentos[ecm] = {} # Chave = q, valor = C_q 

        for q in q_values:
            Nq_mean = np.sum(N**q * P_N)
            momentos[ecm][q] = Nq_mean / N_mean**q # armazena o valor de C_q para cada energia e cada q no dicionário momentos


    Cq = pd.DataFrame.from_dict(momentos, orient="index").sort_index() # transforma o dicionário em DataFrame, onde as linhas são as energias e as colunas são os valores de q.

# Plots
    plt.figure()
    grade = plt.GridSpec(2, 1, height_ratios=[2, 1], hspace=0.05)

    # Painel superior: C_q em função da energia
    superior = plt.subplot(grade[0])
    linhas = []

    for i, q in enumerate(q_values):
        linha, = plt.plot(ticks, Cq[q], estilos[i], color=cores[i], label=rf"$q = {q}$")
        linhas.append(linha)

    plt.title(
        rf"$\mathrm{{{sistema}}}$  $\vert$  {dinamica}  $\vert$  $|\eta| < {eta:.1f}$"
        + "\n" + rf"{obs}  $\vert$  $p_{{\mathrm{{T}}}} > {pt_cuts[pt_cut]}\;\mathrm{{GeV}}/c$",
        loc="left", pad=12, linespacing=5,
    )

    plt.title(
        "PYTHIA 8 / Angantyr\n",
        loc="right", pad=12, linespacing=5,
    )
    plt.ylabel(rf"$C_q = \langle {N_label}^q\rangle / \langle {N_label}\rangle^q$")
    plt.tick_params(labelbottom=False)
    plt.grid()
    plt.margins(y=0.10)

    # Painel inferior: razão em relação à energia de referência
    plt.subplot(grade[1], sharex=superior)

    Rq = Cq / Cq.loc[ecm_ref]

    for i, q in enumerate(q_values):
        plt.plot(ticks, Rq[q], estilos[i], color=cores[i])

    plt.axhline(1, ls="--", color="0.25", zorder=1)
    plt.locator_params(axis="y", nbins=4, steps=[1, 2, 2.5, 5, 10])
    plt.margins(y=0.10)

    plt.ylabel(rf"$C_q/C_q({ecm_ref / 1000:.2f}\,\mathrm{{TeV}})$")
    plt.xlabel(r"$\sqrt{s_{\mathrm{NN}}}\;[\mathrm{TeV}]$")
    plt.xticks(ticks, [f"{e:.2f}" for e in ticks])
    plt.xlim(ticks.min() - margem, ticks.max() + margem)
    plt.grid()

    plt.legend(handles=linhas, loc="upper center",
               bbox_to_anchor=(0.5, -0.38), ncol=4, frameon=False)


    pasta = figures_dir / sistema / dinamica / "ecm_comparison" / observavel / pt_cut
    pasta.mkdir(parents=True, exist_ok=True)

    eta_tag = f"{eta:g}".replace("0.5", "0")
    output_path = pasta / f"Cq_vs_ecm_eta_{eta_tag}.pdf"

    plt.savefig(output_path, bbox_inches="tight")
    plt.close()

    print(f"Saved: {sistema}/{dinamica}/{observavel}/{pt_cut}/eta_{eta_tag}")