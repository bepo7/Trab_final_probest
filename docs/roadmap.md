# Roadmap

Registro do que já foi feito no trabalho, uma entrada por issue resolvida (a mais recente no topo). Cada PR que fecha uma issue acrescenta sua entrada aqui. O objetivo é servir de matéria-prima para a escrita do relatório: cada entrada deve ter o suficiente para virar texto sem precisar reabrir o código.

## Modelo de entrada

```markdown
### #<issue> — <título> (PR #<n>, <data>)

**O que foi feito.** O que a issue acrescenta à análise ou ao relatório.

**Fórmulas.** Expressões usadas, em LaTeX e na notação do curso (ex.: $\hat\mu = \frac{1}{n}\sum_i x_i$).

**Resultados.** Números principais e onde o pipeline grava as tabelas/figuras.

**Decisões.** Escolhas que as próximas issues precisam respeitar, com a justificativa.

**Ressalvas.** Limitações ou observações para discutir no relatório.
```

Seções sem conteúdo podem ser omitidas.

## Entradas

### #52 — Revisão geral do texto do relatório (PR #64, 2026-12-16)

**O que foi feito.** Relemos todas as seções do relatório seguindo as regras de escrita do `AGENTS.md`, sem mudar resultados nem tirar nada que o enunciado pede.
- Frases com várias ideias encadeadas por ponto e vírgula foram divididas (EDA, MLE, Bayes, LRT e Discussão).
- Valores exatos que já estão nas tabelas foram arredondados no texto da EDA (médias do `client10` e do `client13`) e na Discussão (razões de variância, erro da média, diferença entre MLE e \emph{posterior}).
- A EDA deixou de citar a massa negativa da Normal ajustada antes do ajuste ser feito; o número continua na Seção de MLE e na Discussão.
- A correlação de Spearman agora diz a que cliente cada valor se refere.
- A frase sobre $n_t$ maior apontava para a Seção de MLE, que não mostra esse efeito; agora traz o argumento: a variância observada das contagens cresce com $n_t^2$, e a da Binomial com $n_t$.
- A seção de uso de IA deixou de citar a transcrição do enunciado e a divisão do trabalho em tarefas, que serviram só para organizar o próprio assistente.
- Encadeamento didático alinhado ao material da disciplina (MIT 18.05): o MLE é apresentado como o valor que torna os dados mais prováveis antes do $\arg\max$; a preditiva é definida como $p(x_{\text{novo}}\mid D)=\int p(x_{\text{novo}}\mid\theta)\,f(\theta\mid D)\,d\theta$; o peso da \emph{prior} na Normal aparece como precisão da \emph{prior} sobre a precisão total, $w=\frac{1/\tau_0^2}{1/\tau_0^2+n/\sigma^2}$; a aproximação Normal da média cita o Teorema Central do Limite; o LRT explica que $0\le\Lambda\le1$ e define o p-valor em palavras; a Discussão usa o termo potência.
- Passada de estilo sobre todo o texto: a preditiva é definida antes de ser usada, "potência" é definida onde aparece, contrastes do tipo "não X, e sim Y" viraram afirmações diretas e a nota sobre a variância do MLE lembra que as tabelas da EDA dividem por $n-1$.

- Densidade de números: o texto deixou de repetir valores que estão nas tabelas. Ficam só os números que o enunciado pede (no LRT, $\bar Y_A$, $\bar Y_B$, $\bar Y$, $k$, $W_{\text{obs}}$ e o valor crítico) e os arredondados que sustentam um argumento (razões de variância de cerca de 57 e 80 vezes, erro de cerca de 50~Mbps, 20\% de massa abaixo de zero). Saíram, por exemplo, os quartis e médias exatas por cliente na EDA, os intervalos dos histogramas, os p-valores e as faixas de $W$ com o parâmetro de cada servidor, que continuam nas tabelas.

**Decisões.** O arquivo principal do relatório passou a se chamar `report/BernardoPozzato_DanielReboucas.tex`, e o Tectonic gera direto o PDF com o nome exigido no Moodle. Não há mais `main.pdf` nem cópia manual que possa ficar desatualizada.

**Ressalvas.**
- O texto dizia que a cauda superior era o problema da Gamma em todos os grupos, mas no download do `server04` o $q_{0{,}99}$ ajustado (670~Mbps) fica abaixo do observado (784~Mbps), em `outputs/tables/mle_gamma.csv`. A afirmação passou a valer só para os dois clientes, que são os grupos do diagnóstico de ajuste.
- Dois números do texto não vêm de nenhum CSV do pipeline: as correlações de Spearman da EDA ($-0{,}59$ e $-0{,}53$) e o $\hat k\approx14\,500$ do download do `client13` sem os 2 testes abaixo de 500~Mbps. Recalculamos os dois e estão certos, mas não foram movidos para o pipeline nesta issue.

### #62 — Conferir o máximo do MLE da Gamma e escrever $L_1$ no LRT Normal (PR #63, 2026-12-13)

**O que foi feito.** Só texto, sem mudar resultados. A Seção `sec:mle-gamma` agora mostra que a raiz da equação de $k$ é um máximo, como a abertura da seção de MLE promete para todos os modelos. No item 2 do LRT Normal, a verossimilhança $L_1(\mu_A,\mu_B)$ aparece como produto antes de $\ell_1$, como no item 1 e no LRT Gamma.

**Fórmulas.** Com $\hat\beta(k)=k/\bar y$, $\frac{d}{dk}\ell(k,\hat\beta(k))=n\left[\log k-\psi(k)-\left(\log\bar y-\frac1n\sum_i\log y_i\right)\right]$, positiva antes da raiz e negativa depois porque $\log k-\psi(k)$ decresce. $L_1(\mu_A,\mu_B)=\prod_{g}\prod_{i=1}^{n_g}\frac{1}{\sqrt{2\pi\sigma^2}}\exp\!\left(-\frac{(Y_{gi}-\mu_g)^2}{2\sigma^2}\right)$.

### #60 — Remover testes que não protegem nada (PR #61, 2026-12-13)

**O que foi feito.** Saíram cinco testes, de 56 para 51, sem mudar código nem resultados: `test_normal_mass_below_zero` (recalculava a fórmula do próprio código), `test_gamma_k_options_use_the_mle` (só conferia as chaves e $k>0$), `test_select_keeps_only_the_group` (testava um filtro do pandas), `test_normal_mle_recovers_known_parameters` (coberto por `test_normal_mle_uses_divisor_n`) e `test_eda_figures_are_created` (rodava o pipeline em dados sintéticos só para listar figuras; `test_full_pipeline_runs_on_real_data` já exercita os mesmos passos, e o dataset está versionado).

**Decisões.** Ficam os testes que comparam o código com uma referência independente (grade, log-verossimilhanças completas, SciPy, simulação) e os que garantem regras do AGENTS.md (divisor $n$, sentinelas, split cronológico, arredondamento das contagens, proteção da pasta de saídas).

### #56 — Corrigir referência cruzada no LRT Gamma e alinhar a notação da preditiva Beta-prime ao enunciado (PR #59, 2026-12-11)

**O que foi feito.** Só texto, sem mudar resultados. Nas limitações do LRT Gamma, a referência ao mau ajuste da Gamma apontava para a derivação do MLE (`sec:mle-gamma`) e agora aponta para os diagnósticos (`sec:mle-resultados`). Na Seção `sec:bayes-gamma`, a preditiva passa a ser definida como a distribuição de $Y_{\text{novo}}=b_nX$, com $X\sim\text{BetaPrime}(k,a_n)$ ($k$ no fator $x^{k-1}$ e $a_n$ na cauda). Isso deixa a ordem dos parâmetros e o sentido da escala sem ambiguidade.

**Fórmulas.** $p(y\mid\mathbf y)=\frac{1}{b_n}f_X(y/b_n)$, com $f_X(x)=\frac{\Gamma(k+a_n)}{\Gamma(k)\Gamma(a_n)}x^{k-1}(1+x)^{-(k+a_n)}$: é a Eq. (23) do enunciado. O enunciado chama a mesma distribuição de "BetaPrime$(a_n,k)$ escalada por $1/b_n$".

**Ressalvas.** No código, a preditiva já era `scipy.stats.betaprime(k, a_n, scale=b_n)`, coerente com o texto.

### #55 — Restringir a conclusão sobre o peso da prior e justificar melhor a prior da Gamma (PR #58, 2026-12-11)

**O que foi feito.** A *prior* da Gamma, a mesma para todos os grupos, continua igual, e nenhum resultado muda. A Seção `sec:bayes-gamma` agora diz que o centro da *prior* corresponde a um throughput médio que depende de $k$. A Seção `sec:mle-vs-bayes` e a discussão limitam à Normal e à Beta a frase "a *prior* só importaria se valesse dezenas de testes" e citam a exceção da Gamma no `client13`. `bayes_gamma.csv` ganha a coluna `media_y_na_prior_mbps`.

**Fórmulas.** Throughput médio no centro da *prior*: $k/\mathbb E[\beta]=k\,b_0/a_0=100k$ Mbps. Na sensibilidade, uma *prior* com força de $n_0$ testes na Gamma é $a_0=n_0k$, $b_0=n_0k/\beta_0$, e o deslocamento depende de $\beta_0$, não só de $n_0/(n_0+n)$.

**Resultados.** `bayes_gamma.csv`: `media_y_na_prior_mbps` de 130 (download do `client10`) a 34 878 Mbps (download do `client13`). `prior_sensitivity.csv`, Gamma do `client13`: `fracao_deslocada` = 0,115 com $n_0=1$ e 0,566 com $n_0=10$. A *prior* usada vale `n0_prior_vaga` = 0,0029 teste.

**Ressalvas.** A *prior* é vaga para $\beta$, mas não para o throughput. Uma *prior* informativa na Gamma teria de ser centrada num throughput plausível, por exemplo com $b_0/a_0$ escolhido por grupo a partir de $k$.

### #54 — Explicar por que a fração de testes sem perda muda de 33% para 61% no client10 (PR #57, 2026-12-11)

**O que foi feito.** O relatório citava 33,0% de testes sem perda no `client10` (EDA) e 61,4% (MLE) sem ligar um ao outro. A Seção de MLE agora diz que 61,4% são testes com contagem nula e que a diferença vem do arredondamento. A legenda da Tabela `tab:mle-binomial` e a frase dos 55,8% na Beta–Binomial passam a falar em "contagem nula". O 33,0%, que não estava em nenhum CSV, entrou em `outputs/tables/mle_binomial.csv` como a coluna `perda_nula_obs`.

**Fórmulas.** $x_t=\operatorname{round}(n_t\,p_t)=0 \iff p_t<0{,}5/n_t=0{,}0005$ (0,05%) com $n_t=1000$.

**Resultados** (`mle_binomial.csv`). `client10`: `perda_nula_obs` = 0,330 e `zeros_obs` = 0,614; `client13`: 0,0016 e 0,0031.

**Ressalvas.** A Binomial é avaliada nas contagens arredondadas. Os zeros da contagem dependem de $n_t$: com um $n_t$ maior, menos testes cairiam para zero.

### #51 — Revisão geral do código (PR #53, 2026-12-10)

**O que foi feito.** Sem mudar nenhum resultado (as tabelas saem idênticas, exceto pela coluna `dif_abs` removida):

- tirados código sem uso (`eda._fmt`, `eda._fmt_sci`, `Variable.decimals`, `NormalFit.loglik`, `pipeline.SEED`);
- `RTT` e `THROUGHPUT` definidos uma vez em `ndt.data`, e `Group.sample` no lugar do `select(df)[v].dropna().to_numpy()` repetido;
- `bayes.normal_normal` e `bayes.gamma_gamma` passam a exigir `sigma2` e `k`, sem o padrão (MLE dos dados recebidos) que escondia a decisão da #43;
- `ndt.sensitivity` sem as sobras da figura apagada (grid de 141 forças e `curves()`): `table()` monta as linhas direto;
- `load`/`clean` sem as opções `n_clients`/`n_servers`, que ninguém passava, e `mle_vs_bayes` sem a coluna `dif_abs`, que o relatório não usa (é a única tabela que muda);
- o pipeline se recusa a apagar uma pasta `--out` que tenha algo além de `tables/` e `figures/` (antes, `--out .` apagaria o repositório);
- comentários e docstrings sem números de issue, referências ao roadmap ou justificativas que pertencem ao relatório; o comentário da prior Gamma, que falava em "k perto de 1", saiu.

### #22 — Reproduzir do zero, compilar o PDF final e conferir o enunciado (PR #49, 2026-12-10)

**O que foi feito.** A partir de um clone limpo, `uv sync`, `uv run ndt-pipeline` (42 arquivos), `uv run pytest` (55 testes) e `tectonic -X compile report/main.tex` (27 páginas) rodam sem passos manuais. O relatório foi conferido item por item contra o enunciado (checklist no PR). O PDF final é `report/BernardoPozzato_DanielReboucas.pdf`, cópia de `report/main.pdf` (comando em `AGENTS.md`).

**Pendente.** O repositório é privado, e o link do relatório devolve 404 para quem não tem acesso. Só o dono (`bepo7`) pode torná-lo público ou convidar a professora.

### #21 — Seção de uso de IA e link para o código (PR #48, 2026-12-10)

**O que foi feito.** Seção única no fim do relatório: os dois autores usaram só o Claude Code; o que o assistente fez (maior parte do código, transcrição do enunciado, tarefas, primeiras versões do texto); o que os autores decidiram e verificaram (decisões de análise, derivações conferidas com o material da disciplina, testes contra cálculos independentes, revisão às cegas); os erros do assistente que encontramos (σ² e k só do treino, #43; excesso de texto); link do repositório.

### #20 — Introdução, discussão e conclusões (PR #47, 2026-12-10)

**O que foi feito.** Introdução com objetivo, análises e três hipóteses iniciais: as diferenças vêm da distância até o servidor; os modelos acertam a média e erram a forma quando o grupo mistura servidores; a prior pesa pouco com centenas de testes. Seção única de Discussão e Conclusão com subseções para MLE/Bayes, teste de hipótese e conclusão; as três hipóteses se confirmam.

**Decisões.** A discussão só cita números que já estão no relatório (e nos CSVs do pipeline). O efeito de usar $\sigma^2$ e $k$ do período de teste fica qualitativo (afeta sobretudo as variâncias preditivas), porque o pipeline não grava mais a versão só com o treino.

### #18 e #43 — LRT Normal para o RTT; σ² e k do MLE completo no Bayes (PR #46, 2026-12-10)

**#43.** O Bayes (Normal–Normal e Gamma–Gamma) e a comparação MLE × Bayes usam agora $\sigma^2$ e $k$ do MLE com todos os testes do grupo (Tabelas `mle_normal` e `mle_gamma`), como o enunciado pede em negrito nas seções 4.1 e 4.3, em vez do MLE só do treino. As médias preditivas quase não mudam; mudam as variâncias preditivas (razão teste/preditiva do RTT: 0,95 a 1,30; preditiva/teste do throughput: 1,7 a 4,2) e o $\beta$ da comparação (diferença máxima posterior × MLE continua 0,55%). O uso do período de teste nesses dois valores fica para as limitações (#20). A sensibilidade à prior (`ndt.sensitivity`) também passou a usar os valores completos; os números citados no relatório (Normal e Beta, 2% e 18%) não mudam. O padrão de `bayes.normal_normal` e `bayes.gamma_gamma` (MLE dos dados recebidos) fica só para os testes; o pipeline sempre passa $\sigma^2$ e $k$.

**#18.** `ndt.lrt.normal_lrt` calcula
$$W=\frac{1}{\sigma^2}\frac{n_An_B}{n_A+n_B}(\bar Y_A-\bar Y_B)^2,$$
e o passo `lrt_normal_step` grava `outputs/tables/lrt_normal.csv` para `server02` × `server04`, download e upload. Como no LRT Gamma, o $\sigma^2$ principal é o MLE da amostra conjunta (modelo sob $H_0$), e o de cada servidor é checagem de robustez. Resultado: $W_{\text{obs}}=695{,}0$ no download e $684{,}3$ no upload (valor crítico 3,841), $H_0$ rejeitada nos seis casos; o RTT médio do `server04` é cerca de 116 ms maior. Teste: o $W$ fechado é igual a $-2(\ell_0-\ell_1)$ calculado direto.

**Ressalvas.** O $\hat\sigma^2$ do `server04` é cerca de 700 vezes o do `server02`, o que contradiz a variância comum do modelo; a decisão não muda.

### #44 — Enxugar o relatório e tirar a geração de LaTeX do código (PR #45, 2026-12-10)

**O que foi feito.** Removidas as funções `*_latex` e `ctx.save_latex`: o código de análise só grava CSV e figuras. O relatório monta as tabelas direto dos CSVs com `pgfplotstable` (macro `\tabela` e estilos `grupo`, `direcao`, `inteiro`, `decimal`, `cientifico` em `report/main.tex`). Texto das Seções 2 a 4 e do LRT reescrito em prosa direta, sem rótulos de parágrafo; relatório de 38 para 25 páginas. O pipeline deixou de gerar as figuras que o relatório não usa.

**Decisões.** Cortados: diagnósticos de MLE dos servidores (só a tabela fica, pois servem ao LRT), tabela de evidência dos modelos e de tamanhos dos grupos, deduções das fórmulas bayesianas que o enunciado já dá, figura de sensibilidade à prior (vira uma frase) e o parágrafo "treino contra período completo" (será revisto na #43). A discrepância de nome do CSV não é mais citada no relatório.

**Estrutura.** Sem `\part`: só seções numeradas. Uma única seção de Discussão e Conclusão no fim (subseções para MLE/Bayes e para o LRT) e uma única seção de IA e link para o código, a última; o link também aparece na introdução. Ver #20 e #21.

**Regras de redação.** Ficaram em `AGENTS.md` ("Writing the report"): citar o enunciado só quando ele motiva uma escolha, todo número do texto vem de um CSV do pipeline, não deduzir de novo as fórmulas que o enunciado dá, seções com subseções abrem com "Nesta seção, ...".

**Ressalvas.** As tabelas da EDA escolhem colunas por posição (`\edatabela`) e supõem 13 clientes e 7 servidores; mudar a ordem das colunas no CSV quebra a tabela sem aviso.

### #17 — LRT Gamma para o throughput (PR #42, 2026-12-10)

**O que foi feito.** `src/ndt/lrt.py`: `LRTResult` (W, valor crítico $\chi^2_{1;1-\alpha}$, p-valor, decisão), `gamma_lrt(a, b, k)` pela fórmula fechada, `gamma_k_options` (MLE de $k$ conjunto e de cada grupo), `table` e `latex` (reutilizáveis na #18). Etapa `lrt_gamma_step` → `outputs/tables/lrt_gamma.{csv,tex}`, download e upload, `server02` (A) × `server04` (B), $\alpha=0{,}05$. Item 4 da Seção 5.1 do relatório. Teste: W da fórmula fechada $=-2(\ell_0-\ell_1)$ com log-verossimilhanças completas (`scipy.stats.gamma`).

**Fórmulas.** $W_{\text{obs}}=2k\left[n_A\log\frac{\bar Y}{\bar Y_A}+n_B\log\frac{\bar Y}{\bar Y_B}\right]$, rejeita se $W_{\text{obs}}>\chi^2_{1;0{,}95}=3{,}841$; p-valor $P(\chi^2_1\ge W_{\text{obs}})$.

**Resultados.** Download: $n_A=574$, $n_B=578$, $\bar Y_A=637{,}1$, $\bar Y_B=196{,}9$, $\bar Y=416{,}2$ Mbps, $k=1{,}360$ (conjunto), $W=512{,}1$, p $=2{,}2\times10^{-113}$. Upload: $\bar Y_A=441{,}4$, $\bar Y_B=157{,}3$, $k=1{,}114$, $W=328{,}4$, p $=2{,}2\times10^{-73}$. Com $\hat k$ de cada servidor, $W$ entre 338 e 968. Rejeita $H_0$ nos seis casos.

**Decisões.** $k$ principal = MLE na amostra conjunta (modelo sob $H_0$); é o menor dos três, logo o teste mais conservador. As duas direções são testadas (o enunciado cita download como exemplo).

**Ressalvas.** $k$ comum não é confirmado pelos MLEs separados (2,57 × 1,89 no download); Gamma ajusta mal (teto, mistura de clientes); independência entre testes do mesmo cliente é discutível. Com $W\ge 85\times$ o valor crítico, nada disso muda a decisão. Interpretação: diferença vem do caminho (RTT 11 × 118 ms; TCP mais lento com RTT alto), não do acesso, pois os 13 clientes testam os dois servidores em proporções parecidas.

### #16 — Sensibilidade à prior (PR #41, 2026-12-10)

**O que foi feito.** Fora do enunciado, mas aprovado pelo usuário como complemento da discussão do "efeito da *prior*" (itens 3.3 e 5.5 do enunciado). `src/ndt/sensitivity.py`: mantém o centro de cada *prior* das #12–#14 e varia a força $n_0$ (testes equivalentes) de $10^{-3}$ a $10^4$; `curves` e `table` para RTT de download, perda e $\beta$ do download dos dois clientes. Etapa `prior_sensitivity_step` → `outputs/figures/prior_sensitivity.pdf` (3 modelos × 2 clientes) e `outputs/tables/prior_sensitivity.csv`. Parágrafo "Sensibilidade à prior" na Seção 4.2.4. Testes: peso $n_0/(n_0+n)$ na Normal e na Beta; curva Gamma vai do MLE à média da *prior*.

**Fórmulas.** Normal: $\tau_0^2=\sigma^2/n_0$ ⇒ $w=\frac{n_0}{n_0+n}$. Beta: $a_0+b_0=n_0n_t$, $a_0=p_0(a_0+b_0)$ ⇒ $w=\frac{n_0}{n_0+n}$. Gamma: $a_0=n_0k$, $b_0=n_0k/\beta_0$ ⇒ $w=\frac{b_0}{b_0+\sum y_i}$.

**Resultados.** *Priors* usadas equivalem a $n_0$ entre 0,002 e 1,1 testes. Fração do caminho MLE → média da *prior*: ~2% com $n_0=10$, ~18% com $n_0=100$, 50% com $n_0=n$, ~96% com $n_0=10^4$ (Normal e Beta); Gamma `client10`: 11% com $n_0=100$; Gamma `client13`: 53% com $n_0=10$ e 92% com $n_0=100$.

**Ressalvas.** Na Gamma, cada teste equivalente pesa $k/\beta_0$ no $b_0$; com $\hat k=307$ no `client13`, a *prior* centrada em 0,01 Mbps$^{-1}$ descreve testes de ~30 000 Mbps, então pesa ~50× mais por teste. Mostra que uma *prior* mal centrada pesa mais quanto mais longe dos dados.

### #15 — Comparar estimativas MLE e bayesianas (PR #40, 2026-12-10)

**O que foi feito.** `src/ndt/compare.py`: `mle_vs_bayes(df, groups)` monta uma linha por parâmetro ($\mu$ do RTT, $p$ da perda, $\beta$ do throughput) com o MLE de todos os testes, o MLE do treino, a média da *posterior* (treino), as diferenças absoluta e relativa ao MLE do treino, a diferença relativa ao MLE de todos e o peso $w$ da *prior*. Etapa `mle_vs_bayes_step` → `outputs/tables/mle_vs_bayes.{csv,tex}`. Texto na Seção 4.2.4 "Comparação entre MLE e Bayes". Teste: a média da *posterior* é $w\cdot$(média da *prior*) $+ (1-w)\cdot$MLE do treino.

**Fórmulas.** $\mu_n=w\mu_0+(1-w)\bar r$, $w=\tau_n^2/\tau_0^2$; $\mathbb E[p\mid D]=w\frac{a_0}{a_0+b_0}+(1-w)\frac{x_{\text{tot}}}{n_{\text{tot}}}$, $w=\frac{a_0+b_0}{a_n+b_n}$; $\mathbb E[\beta\mid\mathbf y]=w\frac{a_0}{b_0}+(1-w)\frac{k}{\bar y}$, $w=b_0/b_n$. MLE de $\beta$ com $k$ fixo: $k/\bar y$.

**Resultados.** $w<0{,}6\%$ em todos os casos ($<10^{-5}$ no RTT do `client13` e na perda). Diferença relativa *posterior* × MLE do treino: no máximo 0,55% ($\beta$ do upload do `client10`), menor que 0,1% em 9 dos 10 parâmetros, sempre na direção da média da *prior*. Diferença relativa ao MLE de todos os testes: perda do `client10` −10,8%; $\beta$ do `client13` −11,9% (download) e −23,4% (upload), por causa da instabilidade de $\hat k$.

**Decisões.** Comparação principal com o MLE **do treino** (isola o efeito da *prior*); o MLE de todos os testes (Seção 3.2) aparece ao lado e o texto deixa claro qual é qual.

**Ressalvas.** Com *priors* vagas e ~450 testes, a *prior* não tem efeito prático; a #16 (sensibilidade, fora do enunciado) só mostraria algo com *priors* muito informativas.

### #14 — Inferência Gamma–Gamma para o throughput com preditiva vs teste (PR #39, 2026-12-09)

**O que foi feito.** Em `src/ndt/bayes.py`: `GammaGamma` (`a_n`, `b_n`, `posterior_mean`, `predictive_mean`, `predictive_var` pelas Eqs. (20)–(25), com erro se $a_n\le1$ ou $a_n\le2$; `predictive()` = `scipy.stats.betaprime(k, a_n, scale=b_n)`) e `gamma_gamma(y, a0, b0, k=None)`, com $k$ = MLE de `y` por padrão. A etapa `bayes_gamma_step` usa o treino de `split.split_group` e compara com o teste. Figuras `plots.bayes_gamma`: densidade preditiva sobre o histograma do teste. Texto em "Gamma–Gamma para o throughput" (Seção 4.2.3). Testes: média e variância preditivas conferem com a `betaprime` escalada e com simulação (β da *posterior*, depois y; semente fixa).

**Fórmulas.** $a_n=a_0+nk$, $b_n=b_0+\sum_i y_i$, $\mathbb E[\beta\mid\mathbf y]=a_n/b_n$, $\mathbb E[Y_{\text{novo}}\mid\mathbf y]=\frac{kb_n}{a_n-1}$, $\mathrm{Var}[Y_{\text{novo}}\mid\mathbf y]=\frac{k(k+a_n-1)b_n^2}{(a_n-1)^2(a_n-2)}$.

**Resultados.** `outputs/tables/bayes_gamma.{csv,tex}`, `outputs/figures/bayes_gamma_{client10,client13}.pdf`.

| Grupo | Direção | $\hat k$ treino | $a_n$ | $b_n$ (Mbps) | $\mathbb E[\beta\mid\mathbf y]$ | $\mathbb E[Y]$ | Var$[Y]$ | Média teste | Var. teste |
|---|---|---|---|---|---|---|---|---|---|
| client10 | download | 1,419 | 661,0 | 114725 | 0,00576 | 246,7 | 43047 | 197,4 | 27113 |
| client10 | upload | 9,292 | 4321,6 | 17471 | 0,24736 | 37,6 | 152 | 37,3 | 80 |
| client13 | download | 307,4 | 138634 | 268048 | 0,51720 | 594,3 | 1152 | 593,5 | 467 |
| client13 | upload | 132,5 | 59753 | 132817 | 0,44989 | 294,5 | 656 | 295,9 | 121 |

Razão var. teste / preditiva: 0,63; 0,53; 0,41; 0,18. Cobertura do intervalo de 95%: 97,0%; 95,0%; 99,5%; 99,0%.

**Decisões.** $k$ = MLE **só do treino** (como $\sigma^2$ na #12); no `client13` ele cai de 348,8/173,1 (todos os dados) para 307,4/132,5. *Prior* $\beta\sim$ Gamma$(a_0=1, b_0=100$ Mbps$)$, com $b_0$ em Mbps porque $\beta$ está em Mbps$^{-1}$: exponencial com $\mathbb E[\beta]=0{,}01$ Mbps$^{-1}$ (throughput médio ~100 Mbps para $k\approx1$).

**Ressalvas.** Ao contrário da perda, a preditiva **superestima** a variância: o throughput tem um teto (plano/enlace: ~425 e 46,5 Mbps no `client10`, ~601 e 303 Mbps no `client13`) e cauda à esquerda, e a Gamma tem cauda à direita, então põe massa acima do teto (intervalo de 95% até 787 Mbps no download do `client10`). Média errada em 49,3 Mbps no download do `client10` pela queda no fim de agosto.

### #13 — Inferência Beta–Binomial para a fração de perda com preditiva vs teste (PR #38, 2026-12-09)

**O que foi feito.** Em `src/ndt/bayes.py`: `BetaBinomial` (`a_n`, `b_n`, `posterior_mean`, `predictive_mean`, `predictive_var` pelas fórmulas do enunciado, `posterior()`, `predictive()` = `scipy.stats.betabinom`) e `beta_binomial(counts, n_packets, a0, b0)`. A etapa `bayes_beta_step` usa as contagens `models.loss_counts` do treino de `split.split_group` e compara com as do teste. Figura `plots.bayes_beta`: pmf preditiva sobre a frequência das contagens do teste. Texto em "Beta–Binomial para a fração de perda" (Seção 4.2.2): $n_t$, $n_{\text{tot}}$, *prior*, tabela, figura e qualidade da previsão. Testes: média e variância preditivas conferem com `scipy.stats.betabinom` e com simulação (semente fixa, 400 mil sorteios).

**Fórmulas.** $a_n=a_0+x_{\text{tot}}$, $b_n=b_0+(n_{\text{tot}}-x_{\text{tot}})$, $\mathbb E[p\mid D]=\frac{a_n}{a_n+b_n}$, $\mathbb E[X_{\text{novo}}\mid D]=n_\star\frac{a_n}{a_n+b_n}$, $\mathrm{Var}[X_{\text{novo}}\mid D]=n_\star\frac{a_nb_n(a_n+b_n+n_\star)}{(a_n+b_n)^2(a_n+b_n+1)}$.

**Resultados.** `outputs/tables/bayes_beta.{csv,tex}`, `outputs/figures/bayes_beta.pdf`.

| Grupo | $n_{\text{tot}}$ | $x_{\text{tot}}$ | $a_n$ | $b_n$ | $\mathbb E[p\mid D]$ | $\mathbb E[X]$ | Var$[X]$ | Média teste | Var. teste |
|---|---|---|---|---|---|---|---|---|---|
| client10 | 465000 | 6130 | 6131 | 458871 | 0,013185 | 13,18 | 13,04 | 18,52 | 1023,67 |
| client13 | 451000 | 23980 | 23981 | 427021 | 0,053173 | 53,17 | 50,46 | 53,82 | 153,84 |

Razão var. teste / preditiva: 78,5 e 3,0. Cobertura do intervalo preditivo de 95%: 8,0% (`client10`, [7, 21]) e 77,2% (`client13`, [40, 67]). Zeros no teste do `client10`: 55,8%, contra $P(X=0)=1{,}7\times10^{-6}$. DP da *posterior* de $p$ no `client10`: 0,00017; a média do teste fica a ~32 DPs.

**Decisões.** *Prior* uniforme Beta(1, 1), não informativa (equivale a 2 pacotes). $n_\star=n_t=1000$ (um teste). Variância do teste com divisor $n$.

**Ressalvas.** Com $a_n+b_n\sim 4{,}5\times10^5$, a variância preditiva é praticamente a Binomial: a *prior* conjugada só modela incerteza sobre um $p$ comum, não a variação de $p$ entre testes (sobredispersão da #10). A *posterior* é estreita demais para acompanhar a mudança de nível do `client10` no fim de agosto. Na #16, a *prior* só terá efeito visível se for da ordem de $a_0+b_0\sim10^5$.

### #12 — Inferência Normal–Normal para o RTT com preditiva vs teste (PR #37, 2026-12-09)

**O que foi feito.** Novo módulo `src/ndt/bayes.py` (os modelos das #13 e #14 entram nele): `NormalNormal` com `tau_n2`, `mu_n`, `prior_weight`, `prior()`, `posterior()`, `predictive()`; `normal_normal(r, mu0, tau0_2, sigma2=None)` usa por padrão $\hat\sigma^2_{\text{MLE}}$ de `r`. A etapa `bayes_normal_step` aplica ao RTT de download e upload de `client10` e `client13` com o treino de `split.split_group` e compara com o teste. Gráfico `plots.bayes_normal`: à esquerda, *prior* e *posterior* de $\mu$ com a média de treino e a do teste; à direita, preditiva sobre o histograma do teste. Texto em "Normal–Normal para o RTT" (Seção 4.2.1): variância conhecida, *prior*, tabela, figuras e qualidade da previsão. Teste: a *posterior* conjugada confere com a *posterior* por grade (prior × likelihood normalizado) em média, variância e densidade.

**Fórmulas.** $\tau_n^2=\left(\frac{1}{\tau_0^2}+\frac{n}{\sigma^2}\right)^{-1}$, $\mu_n=\tau_n^2\left(\frac{\mu_0}{\tau_0^2}+\frac{n\bar r}{\sigma^2}\right)$, $R_{\text{novo}}\mid\mathbf r\sim\mathcal N(\mu_n,\sigma^2+\tau_n^2)$, $\mathbb E[R_{\text{novo}}\mid\mathbf r]=\mu_n$; peso da *prior* $w=\tau_n^2/\tau_0^2$ em $\mu_n=w\mu_0+(1-w)\bar r$.

**Resultados.** `outputs/tables/bayes_normal.{csv,tex}`, `outputs/figures/bayes_normal_{client10,client13}.pdf`.

| Grupo | RTT | $n$ treino | $\hat\sigma^2$ treino | $\mu_n$ | $\tau_n^2$ | Var. preditiva | Média teste | Var. teste |
|---|---|---|---|---|---|---|---|---|
| client10 | download | 465 | 10866,1 | 87,83 | 23,31 | 10889,4 | 85,80 | 10242,9 |
| client10 | upload | 465 | 8941,5 | 68,41 | 19,19 | 8960,6 | 66,28 | 8382,2 |
| client13 | download | 451 | 32,42 | 11,70 | 0,072 | 32,49 | 11,85 | 30,82 |
| client13 | upload | 451 | 21,69 | 12,96 | 0,048 | 21,74 | 13,05 | 32,42 |

Peso da *prior*: 0,23% e 0,19% no `client10`, menor que $10^{-5}$ no `client13`. Média do teste a menos de 0,6 $\tau_n$ de $\mu_n$ em todos os casos. Razão var. teste / var. preditiva: 0,94; 0,94; 0,95; 1,49. Massa preditiva abaixo de zero: 20,0% e 23,5% no `client10`. Cobertura do intervalo preditivo de 95% (CSV, `cobertura_95`): 100% no `client10`, 99,0% e 97,9% no `client13`.

**Decisões.** $\sigma^2$ é o MLE (divisor $n$) **só do treino**, não o da Tabela de MLE (todos os dados), para a previsão não usar informação do teste; a #14 deve fazer o mesmo com $\hat k$. *Prior* fracamente informativa e igual para todos: $\mu_0=100$ ms, $\tau_0^2=100^2$ ms² (95% entre −96 e 296 ms), não tirada dos dados. Variância do teste com divisor $n$, como $\hat\sigma^2$.

**Ressalvas.** Com ~450 testes, a *prior* quase não pesa; a #16 (sensibilidade) deve usar *priors* bem mais concentradas para ver algum efeito. A preditiva acerta média e ordem de grandeza da variância, mas não a forma: no `client10` o RTT é bimodal (~10 e ~220 ms) e o intervalo de 95% cobre tudo por ser largo demais. No `client13`, $\sigma^2$ é inflado por poucos RTTs isolados (89 e 117 ms no treino) e um único teste de ~80 ms domina a variância do teste (por isso a razão 1,49 no upload).

### #11 — Dividir os dados em treino e teste de forma reprodutível (PR #36, 2026-12-09)

**O que foi feito.** `src/ndt/split.py`: `chronological_split` ordena pelo horário (ordenação estável) e põe os `round(0.7 n)` testes mais antigos no treino; `split_group(df, group)` aplica a um grupo. A etapa `split_step` grava `outputs/tables/split_sizes.{csv,tex}` e `split_means.csv` (média e dp de cada variável no treino e no teste). Texto e tabela no parágrafo "Divisão em treino e teste" da Seção 4.2.

**Resultados.**

| Grupo | Testes | Treino | Teste | Treino (UTC) | Teste (UTC) |
|---|---|---|---|---|---|
| client10 | 664 | 465 | 199 | 01/08 00:02 – 21/08 17:50 | 21/08 18:38 – 30/08 22:22 |
| client13 | 644 | 451 | 193 | 01/08 19:09 – 22/08 01:39 | 22/08 04:20 – 30/08 22:45 |

Médias treino → teste (`split_means.csv`): client10 download 246,5 → 197,4 Mbps, perda 0,0132 → 0,0185, RTT down 87,8 → 85,8 ms; client13 praticamente igual (download 594,1 → 593,5; RTT down 11,70 → 11,85; perda 0,0532 → 0,0538). Proporção de testes com RTT > 100 ms no client10: 35,1% × 34,7%.

**Decisões.**
- **Divisão cronológica**, não aleatória: o enunciado fala em prever o "período de teste"; a aleatória daria treino e teste com a mesma distribuição por construção (avaliação otimista). Determinística, sem semente; a regra do AGENTS.md sobre semente vale para divisões aleatórias e simulações.
- Mesma divisão para os três modelos bayesianos; só a Parte 1 (client10, client13).

**Ressalvas.** Há mudança de nível no download e na perda do client10 entre os períodos; a preditiva, calculada com o treino, deve errar a média do teste nessas variáveis. Para a #12–#14: o enunciado manda usar $\hat\sigma^2_{\text{MLE}}$ e $\hat k_{\text{MLE}}$ da Seção 3.2 (calculados com todos os dados do grupo na #8/#9); usar esses valores no Bayes inclui informação do período de teste. Decidir lá se reestima no treino (mais limpo) ou segue o enunciado à letra, e justificar.

### #10 — Ajustar Binomial por MLE à fração de perda e diagnosticar o ajuste (PR #35, 2026-12-09)

**O que foi feito.** `ndt.mle.binomial_mle` ($\hat p=x_{\text{tot}}/n_{\text{tot}}$, $n_{\text{tot}}=n_t\cdot$testes) sobre as contagens de `models.loss_counts` ($n_t=1000$). A etapa `binomial_mle_step` (só Parte 1: a perda não entra no LRT) grava `outputs/tables/mle_binomial.{csv,tex}` e `outputs/figures/mle_binomial.pdf` (frequência das contagens × pmf ajustada; QQ plot contra `binom.ppf`). Texto no parágrafo "Binomial (perda)" da Seção 4.1.4.

**Fórmulas.** $\hat p=x_{\text{tot}}/n_{\text{tot}}$; $\mathrm{Var}_{\text{Bin}}=n_t\hat p(1-\hat p)$; $P(X_t=0)=(1-\hat p)^{n_t}$; erro padrão $\sqrt{\hat p(1-\hat p)/n_{\text{tot}}}$.

**Resultados** (`mle_binomial.csv`).

| Grupo | Testes | $n_{\text{tot}}$ | $x_{\text{tot}}$ | $\hat p$ | Var obs. | Var Bin. | Razão | Zeros obs. | $P(X=0)$ |
|---|---|---|---|---|---|---|---|---|---|
| client10 | 664 | 664 000 | 9 815 | 0,014782 | 827,7 | 14,56 | 56,8 | 0,614 | 3,4×10⁻⁷ |
| client13 | 644 | 644 000 | 34 367 | 0,053365 | 146,6 | 50,52 | 2,9 | 0,003 | 1,5×10⁻²⁴ |

client13: dp das contagens 12,1 × 7,1 da Binomial. client10: 11 testes com mais de 100 perdas (máximo 193).

**Decisões.** Nenhuma nova: $n_t=1000$ e o arredondamento vêm da #7.

**Ressalvas.** Sobredispersão = $p$ varia entre testes (servidor, horário, congestionamento); contagem vira mistura de Binomiais. $\hat p$ estima bem a perda média, mas a incerteza Binomial é otimista (fator ≈ 7,5 no erro padrão do client10). A preditiva Beta–Binomial (#13) deve subestimar a variância do teste.

### #9 — Ajustar Normal por MLE ao RTT e diagnosticar o ajuste (PR #34, 2026-12-09)

**O que foi feito.** `ndt.mle.normal_mle` ($\hat\mu=\bar r$, $\hat\sigma^2=\frac1n\sum_i(r_i-\bar r)^2$, divisor $n$) e a etapa `normal_mle_step`, nos quatro grupos e nas duas direções: `outputs/tables/mle_normal.{csv,tex}` e `outputs/figures/mle_normal_<grupo>.pdf` (mesmos diagnósticos da #8). Texto no parágrafo "Normal (RTT)" da Seção 4.1.4.

**Resultados** (`mle_normal.csv`; ms e ms²).

| Grupo | RTT | $n$ | $\hat\mu$ | $\hat\sigma^2$ | $\hat\sigma$ | $P(R<0)$ |
|---|---|---|---|---|---|---|
| client10 | down | 664 | 87,20 | 10 680,2 | 103,35 | 0,199 |
| client10 | up | 664 | 67,73 | 8 774,7 | 93,67 | 0,235 |
| client13 | down | 644 | 11,75 | 31,94 | 5,65 | 0,019 |
| client13 | up | 644 | 12,99 | 24,91 | 4,99 | 0,005 |
| server02 | down | 574 | 11,42 | 6,45 | 2,54 | ≈ 0 |
| server02 | up | 575 | 13,06 | 18,43 | 4,29 | 0,001 |
| server04 | down | 578 | 127,81 | 4 431,2 | 66,57 | 0,027 |
| server04 | up | 579 | 129,12 | 4 588,2 | 67,74 | 0,028 |

- server02: único grupo com um só regime e melhor ajuste; assimétrico à direita (mínimo 7,0 ms; $q_{0,99}$ up obs. 24,7 × mod. 23,0).
- client10: dois aglomerados (5–25 e 215–260 ms), QQ com dois patamares; $q_{0,01}$ ajustado −153,2 ms.
- server04: três aglomerados — ≈ 10 ms (todos os testes de client11 e client13), ≈ 118 ms (maioria), 215–245 ms (client10 e client12).
- client13: valores discretos (resolução 1 ms), upload com três modos por bloco de servidores; testes de 80 e 117 ms inflam $\hat\sigma$.

**Decisões.**
- Estes $\hat\sigma^2$ (divisor $n$) são a variância conhecida da Normal–Normal (#12) e do LRT (#18). Para o LRT, a #18 decide se usa um $\sigma^2$ conjunto dos dois servidores (eles diferem muito: 6,45 × 4 431 ms² no download).

**Ressalvas.** A Normal funciona como modelo para $\mu$ (só $\bar r$ e $\hat\sigma^2$ entram nas inferências), mas probabilidades de RTTs individuais, como a preditiva da #12, herdam a massa negativa e a mistura de regimes.

### #8 — Ajustar Gamma por MLE ao throughput e diagnosticar o ajuste (PR #33, 2026-12-09)

**O que foi feito.** `ndt.mle.gamma_mle` (raiz de $\log k-\psi(k)=\log\bar y-\overline{\log y}$ por Brent, com intervalo inicial em torno da aproximação de Minka; $\hat\beta=\hat k/\bar y$) e `GammaFit.dist()` (SciPy com `scale = 1/β`). A etapa `gamma_mle_step` ajusta download e upload nos quatro grupos (Partes 1 e 2), grava `outputs/tables/mle_gamma.{csv,tex}` e `outputs/figures/mle_gamma_<grupo>.pdf` (histograma em densidade + pdf ajustada; QQ plot). `plots.fit_diagnostics` é genérico e será reusado na #9. Texto na Seção 4.1.4 do relatório.

**Resultados** (`mle_gamma.csv`; $\hat\beta$ em Mbps$^{-1}$).

| Grupo | Variável | $n$ | $\bar y$ | $\hat k$ | $\hat\beta$ |
|---|---|---|---|---|---|
| client10 | download | 664 | 231,79 | 1,3012 | 0,005614 |
| client10 | upload | 664 | 37,35 | 9,9355 | 0,266025 |
| client13 | download | 644 | 593,93 | 348,78 | 0,587241 |
| client13 | upload | 644 | 294,76 | 173,13 | 0,587366 |
| server02 | download | 574 | 637,07 | 2,5696 | 0,004033 |
| server02 | upload | 575 | 441,35 | 1,1477 | 0,002600 |
| server04 | download | 578 | 196,92 | 1,8903 | 0,009599 |
| server04 | upload | 579 | 157,25 | 1,9754 | 0,012562 |

- Cauda superior do modelo muito além do teto: client10 download $q_{0,99}$ modelo 937,7 × máx. obs. 425,0 Mbps ($P(Y>425)=14{,}7\%$ no modelo); server02 download $q_{0,99}$ modelo ≈ 1900 Mbps, $P(Y>1000)=16{,}3\%$.
- client13: dp modelo 31,8 × obs. 22,0 Mbps. Sem os 2 testes < 500 Mbps (133,0 e 305,1), $\hat k$ iria de 348,8 para ≈ 14 478 (dp 4,9 Mbps). Sensibilidade do MLE a valores pequenos via $\overline{\log y}$.
- server04: multimodal pelos tetos dos clientes (mediana do download ≈ 170 Mbps na maioria; 79–101 em client05/08/10/12; 597 em client13; 703 em client11). QQ plot segue a reta até ≈ 200 Mbps: melhor ajuste dos quatro.

**Decisões.**
- Ajuste feito nos quatro grupos; a #17 escolhe qual $k$ usar no LRT (de cada servidor ou conjunto) e qual direção.
- Nenhum valor extremo removido (só os sentinelas da #2); a sensibilidade é discutida no texto.
- Histograma dos diagnósticos: mesmo corte 0,5%–99,5% da EDA, mas alturas divididas pelo $n$ total, para comparar com a densidade.

**Ressalvas.** A Gamma é inadequada para variáveis com teto e mistura de regimes; na #14, $k$ fixo em $\hat k$ do client13 (≈ 349) torna a preditiva muito concentrada, e $\hat k$ é instável a 2 observações. No LRT (#17), $k$ comum aos dois grupos é uma hipótese forte: os $\hat k$ de server02 e server04 diferem (2,57 × 1,89 no download).

### #7 — Definir e justificar o modelo candidato de cada variável (PR #32, 2026-12-09)

**O que foi feito.** `src/ndt/models.py` fixa os modelos (`MODELS`), o número de pacotes `N_PACKETS = 1000` e a conversão `loss_counts` ($x_t=\operatorname{round}(n_t p_t)$, metades para cima, NaN descartado). A etapa `models_step` grava `outputs/tables/models_evidence.{csv,tex}` com evidência para os quatro grupos. Seção 3.4 do relatório: tabela variável → modelo → parâmetros → justificativa, tabela de evidência e discussão; a Seção 4.1.2 passou a citar $n_t=1000$.

**Fórmulas.** Assimetria implicada: Gamma $2\,\mathrm{CV}$; Normal 0; Binomial $(1-2p)/\sqrt{n_t p(1-p)}$. Índice de dispersão $D=\mathrm{Var}(x_t)/[n_t\hat p(1-\hat p)]$ (1 sob a Binomial). Como $x_t\approx n_t p_t$, $\mathrm{Var}(x_t)\propto n_t^2$ e $D\propto n_t$.

**Resultados** (`models_evidence.csv`).
- Throughput (Gamma): assimetria obs. × Gamma — client10 down $-0{,}01$ × $1{,}43$, up $-1{,}44$ × $0{,}50$; client13 down $-17{,}84$ × $0{,}07$, up $-8{,}80$ × $0{,}11$; server02 down $-0{,}98$ × $0{,}87$; **server04 down $1{,}96$ × $1{,}80$** (bom).
- RTT (Normal): client10 assimetria $0{,}66$/$1{,}19$ e massa abaixo de zero $0{,}199$/$0{,}235$; client13 assimetria $12{,}75$/$9{,}37$ (poucos extremos); server04 quase simétrico ($-0{,}02$/$0{,}06$), massa < 0 de 2,7%.
- Perda (Binomial, $n_t=1000$): $\hat p$ client10 0,01478, client13 0,05336, server02 0,01987, server04 0,01943. $D$ = 56,8 / 2,9 / 41,7 / 82,7. Zeros após arredondar: 61,4% (client10; 33,0% de perda exatamente nula), 0,3% (client13). Com $n_t=10\,000$: $\hat p$ do client10 0,01481 e $D$ = 567.

**Decisões.**
- Modelos do enunciado mantidos (Gamma shape/rate, Normal, Binomial), porque as priors conjugadas e os LRTs dependem deles; os desvios entram nas limitações.
- **$n_t = 1000$** (sugestão do enunciado): $\hat p$ é insensível a $n_t$, mas $D\propto n_t$, então um $n_t$ "realista" (≥ $10^4$ pacotes por teste NDT) só pioraria a adequação; não há no dataset informação para estimar o número real de pacotes.
- Justificativa da Normal: inferência é sobre $\mu$, e posterior Normal–Normal e LRT dependem dos dados só por $\bar r$, aproximadamente Normal pelo TCL ($n \ge 574$).

**Ressalvas.** Gamma não reproduz tetos nem bimodalidade (client10/client13): esperar bom ajuste da média e ruim da forma nos QQ plots (#8). Normal põe ≈ 20% de massa em RTT negativo no client10 (#9, preditiva da #12). Binomial muito sobredispersa no client10 (#10, #13): a preditiva Beta–Binomial vai subestimar a variância das contagens de teste.

### #6 — Gerar e comentar histogramas, boxplots e scatter dos grupos selecionados (PR #31, 2026-12-09)

**O que foi feito.** `src/ndt/plots.py` e a etapa `plots_step` geram, em PDF vetorial (`outputs/figures/`): `eda_hist_<variavel>.pdf` (dois painéis, client10 e client13), `eda_box_part1.pdf` e `eda_box_part2.pdf` (cinco variáveis, dois grupos na mesma escala) e `eda_scatter_rtt_download.pdf`. Texto e figuras na Seção 3.3 (`report/secoes/eda.tex`). Teste de fumaça em `tests/test_pipeline.py` confere que as 8 figuras são criadas.

**Resultados** (para a #7 e as limitações).
- Throughput com **teto** nos dois clientes e cauda à esquerda: client13 com 99,1% do download entre 580 e 601,3 Mbps; upload máximo de 46,5 (client10) e 302,9 Mbps (client13). Nada da cauda direita da Gamma.
- client10 **bimodal** em throughput e RTT, pela mistura de servidores: RTT < 100 ms → download mediano 400,3 Mbps (máx. 425); RTT > 100 ms (34,9% dos testes; server04–06 e parte do server07) → 78,5 Mbps. RTT: 5–20 ms × 216–260 ms.
- client13: RTT de download entre 7 e 16 ms, em "pente" (87,1% múltiplos de 1 ms); RTT de upload com três modos por bloco de servidores (8,7 / 10,1 / 15,0 ms).
- Perda: client10 com 33,0% de zeros e 68,4% abaixo de 0,003, cauda até ≈ 0,12; client13 sem zeros, 99% entre 0,025 e 0,075.
- server04: RTT concentrado perto de 118 ms, com 86 testes abaixo de 50 ms e os testes de client10/client12 acima de 200 ms.
- Scatter RTT × download: Spearman −0,59 (client10) e −0,53 (client13); relação decrescente e não linear.

**Decisões.**
- Cores fixas por grupo: primeiro grupo azul `#257de0`, segundo laranja `#f47230`, em todas as figuras. Rótulos e unidades em português.
- Histogramas com 40 classes e eixo $x$ entre os quantis 0,5% e 99,5% de cada grupo; o título informa quantos valores ficaram fora (todos aparecem nos boxplots). Contagens, não densidade (a densidade ajustada entra na #8–#10).
- Scatter: RTT de download × throughput de download, justificado pela relação vazão TCP ≈ janela/RTT; RTT em escala log.

**Ressalvas.** Os modelos sugeridos pelo enunciado (Gamma para throughput, Normal para RTT) não descrevem bem dados bimodais ou com teto; isso deve ser registrado na #7 e discutido nas limitações. A Binomial com $p$ constante parece mais plausível para o client13 do que para o client10 (excesso de zeros e cauda longa).

### #5 — Selecionar e justificar os grupos para modelagem e para o LRT (PR #30, 2026-12-09)

**O que foi feito.** Grupos definidos em `src/ndt/groups.py` (`PART1`, `PART2`, com `Group.select(df)`), único ponto usado pelas etapas seguintes. A etapa `groups_step` grava `outputs/tables/groups_sizes.{csv,tex}`. Justificativa escrita no relatório (Seção 3.2, `report/secoes/eda.tex`) e referenciada na Parte II (`lrt.tex`).

**Resultados** (`groups_sizes.csv`).

| Parte | Grupo | Testes | Down | Up | RTT down | RTT up | Perda |
|---|---|---|---|---|---|---|---|
| 1 | client10 | 664 | 664 | 664 | 664 | 664 | 664 |
| 1 | client13 | 644 | 644 | 644 | 644 | 644 | 644 |
| 2 | server02 | 576 | 574 | 575 | 574 | 575 | 574 |
| 2 | server04 | 579 | 578 | 579 | 578 | 579 | 578 |

**Decisões.**
- **Parte 1: client10 × client13.** Opostos nas cinco variáveis: download 231,8 (dp 166) × 593,9 (dp 22) Mbps; upload 37,3 × 294,8 Mbps; RTT down médio 87,2 ($q_{0,99}$ 246) × 11,7 ($q_{0,99}$ 20,2) ms; perda mediana 0,0001 (cauda até $q_{0,99}$ 0,109) × 0,056 (99,5% dos testes acima de 0,01). São os dois clientes com mais testes e têm a mesma composição de servidores (51,7% e 50,5% com o server07, 45–59 testes com cada um dos outros), então a diferença não vem dos servidores. Formas bem distintas (concentrada × dispersa) para discutir o ajuste.
- **Parte 2: server02 × server04.** Um servidor de cada bloco (próximo: RTT down mediano 11 ms, download médio 637,1 Mbps; distante: 118,4 ms e 196,9 Mbps), o de maior $n$ em cada bloco. Comparar servidores isola o efeito do grupo: cada um foi testado pelos 13 clientes em quantidades parecidas (32–65 e 28–59 por cliente), enquanto as estatísticas dos clientes são dominadas pelo server07. O server07 ficou de fora por misturar os dois regimes de RTT.

**Ressalvas.** Mesmo dentro de um cliente, os dados misturam servidores próximos e distantes (o client10, por exemplo, tem RTT bimodal); isso deve aparecer nos gráficos (#6) e limitar o ajuste Normal/Gamma (#8, #9). No LRT, a diferença entre server02 e server04 é grande e a rejeição de $H_0$ é esperada; o interesse está no tamanho da estatística e na discussão das hipóteses do modelo (variância/shape comuns aos dois grupos).

### #4 — Gerar tabelas de estatísticas descritivas por cliente e por servidor (PR #29, 2026-12-09)

**O que foi feito.** `ndt.eda.stats_table` calcula, para cada variável, $n$, média, mediana, variância, desvio padrão e cinco quantis, por cliente, por servidor e no total. A etapa `descriptive_step` grava `outputs/tables/eda_stats_<variavel>.csv` (unidade no nome de cada coluna) e `.tex` (booktabs, vírgula decimal), que o relatório inclui com `\input` na Seção 3.1 (`report/secoes/eda.tex`), junto com a justificativa dos quantis e os comentários.

**Fórmulas.** $\bar x=\frac1n\sum_i x_i$, $s^2=\frac{1}{n-1}\sum_i(x_i-\bar x)^2$, $s=\sqrt{s^2}$; quantis pela interpolação linear padrão do NumPy (`np.quantile`).

**Resultados** (números para o texto).
- Servidores em dois blocos: server01–03 próximos (RTT down mediano 11 ms, dp ≈ 2,5 ms; throughput down médio ≈ 640 Mbps) e server04–06 distantes (RTT down mediano ≈ 118 ms, $q_{0,90}$ > 223 ms; throughput down médio ≈ 200 Mbps). Perda: mediana 0 nos distantes, mas $q_{0,99}$ ≈ 0,19–0,20 (≈ 0,11 nos próximos). server07 mistura os regimes no RTT de download (mediana 9 ms, $q_{0,90}$ 117 ms) e tem o menor RTT de upload (média 7,6 ms).
- Clientes 01–04, 06, 07, 09 parecidos (download médio 584–650 Mbps, mediana 800–894, bimodal: $q_{0,25}$ ≈ 175 e $q_{0,75}$ ≈ 900 Mbps).
- Destaques: client13 muito estável (download 593,9 ± 22 Mbps, upload 294,8 ± 16,6 Mbps) mas com perda constante ≈ 0,056; client11 e client13 com RTT baixo com qualquer servidor (≈ 12 ms); client10 e client12 com RTT alto (média ≈ 87 ms, $q_{0,99}$ > 240 ms); client10 com o menor throughput (download 231,8, upload 37,3 ± 9,3 Mbps); client12 com a menor perda (0,0006); client05 e client08 com as maiores perdas (médias 0,063 e 0,051); client09 com upload muito disperso.

**Decisões.**
- Quantis pela cauda ruim: throughput $q_{0,01}, q_{0,05}, q_{0,10}$ (taxa garantida em 95/99% dos testes); RTT e perda $q_{0,90}, q_{0,95}, q_{0,99}$ (p95/p99 de SLA); quartis em todas para a dispersão.
- Variância descritiva com divisor $n-1$; a do MLE (divisor $n$) fica na #9.
- `Context.save_latex` grava fragmentos `.tex` em `outputs/tables/`; o relatório os inclui com `\input{../outputs/tables/<nome>.tex}`. Tabelas do relatório vêm do pipeline; o texto digita os números.

**Ressalvas.** Com ≈ 500 testes por grupo, $q_{0,01}$ e $q_{0,99}$ dependem de ≈ 5 observações por ponta. As estatísticas por cliente são dominadas pelo server07 (47–56% dos testes de cada cliente). Candidatos óbvios para a #5: client13 (estável, perda alta) contra um cliente "típico", ou server01–03 contra server04–06 no LRT.

### #24 — Criar esqueleto do relatório e escrever derivações e especificação dos modelos (PR #28, 2026-12-09)

**O que foi feito.** Relatório LaTeX em `report/main.tex`, compilado com `tectonic -X compile report/main.tex` (gera `report/main.pdf`, ignorado pelo git). Duas partes, seguindo as duas estruturas do enunciado: Parte I (Introdução, Descrição do Dataset, EDA, Modelagem e Inferência, Discussão e Conclusão, Uso de IA e link) e Parte II (Teste de Hipótese, Discussão e Conclusão, Uso de IA e link). Cada seção é um arquivo em `report/secoes/`; o que falta está marcado com `\afazer{...}`, em vermelho, citando a issue responsável. A seção do dataset (#2) já está incluída. Escritos por completo: derivações MLE (`modelagem.tex`), especificação dos três modelos bayesianos (`modelagem.tex`) e itens 1–3 dos dois LRTs (`lrt.tex`).

**Fórmulas.**
- Normal: $\hat\mu=\bar r$, $\hat\sigma^2=\frac1n\sum_i(r_i-\bar r)^2$ (Hessiana diagonal negativa).
- Binomial: $\ell(p)=C+x_{\text{tot}}\log p+(n_{\text{tot}}-x_{\text{tot}})\log(1-p)$, $\hat p=x_{\text{tot}}/n_{\text{tot}}$.
- Gamma (shape/rate): $\hat\beta=\hat k/\bar y$; $\hat k$ é a raiz de $\log k-\psi(k)=\log\bar y-\frac1n\sum_i\log y_i$, única porque o lado direito é $>0$ (Jensen) e $\log k-\psi(k)$ decresce de $+\infty$ a $0$.
- Bayes: posteriores e preditivas (1)–(25) do enunciado, com a dedução de cada posterior (núcleo da família) e das preditivas (integral sobre a posterior; média e variância da Gamma–Gamma pelas leis totais, com $\mathbb E[\beta^{-1}]=b_n/(a_n-1)$ e $\mathbb E[\beta^{-2}]=b_n^2/((a_n-1)(a_n-2))$).
- LRT Gamma: $\hat\beta=k/\bar Y$ sob $H_0$, $\hat\beta_g=k/\bar Y_g$ sob $H_1$; $C$ e $-nk$ cancelam e $-2\log\Lambda=2k[n_A\log(\bar Y/\bar Y_A)+n_B\log(\bar Y/\bar Y_B)]$.
- LRT Normal: decomposição $\sum_i(Y_{gi}-\bar Y)^2=\sum_i(Y_{gi}-\bar Y_g)^2+n_g(\bar Y_g-\bar Y)^2$ leva a $W=\frac{1}{\sigma^2}\frac{n_An_B}{n_A+n_B}(\bar Y_A-\bar Y_B)^2$, o quadrado do $z$ de duas médias.

**Decisões.**
- $\log$ é o logaritmo natural (o material do curso escreve $\ln$; mantivemos $\log$ como no enunciado e avisamos no texto).
- Números entram digitados a partir de `outputs/tables/`, sem macros geradas; figuras via `\graphicspath{{../outputs/figures/}}` (basta `\includegraphics{nome}`).
- As duas seções "Uso de IA e link" do enunciado (Partes 1 e 2) foram mantidas separadas; a #21 decide se a segunda só remete à primeira.

**Verificação.** As identidades foram conferidas numericamente com dados simulados (scipy): $-2\log\Lambda$ das duas fórmulas fechadas igual a $2(\ell_1-\ell_0)$ calculado direto; média, variância e densidade da preditiva Gamma–Gamma iguais às da `betaprime(k, a_n, scale=b_n)` e à integral numérica; variância da Beta–Binomial igual à da `betabinom`; raiz de $\log k-\psi(k)$ igual ao `gamma.fit`. As derivações seguem as páginas 04, 06 e 10 do material da disciplina (Exemplos 6.2, 10.3 e 10.5; Normal–Normal e Gama na seção 4).

**Ressalvas.** Na Binomial, a regra para obter $x_t$ da fração ($x_t=n_t p_t$ arredondado ou não) fica para a #10; a derivação vale para qualquer escolha. No LRT Normal, falta decidir na #18 qual $\hat\sigma^2_{\text{MLE}}$ usar (dos dois grupos juntos ou de toda a variável).

### #2 — Carregar, validar e descrever o dataset (PR #27, 2026-12-09)

**O que foi feito.** `ndt.data.load` lê o CSV, converte para as unidades de trabalho, trata os valores sentinela e valida o domínio; o pipeline usa essa função e entrega os dados prontos em `ctx.data`. A etapa `dataset_step` grava as tabelas da descrição do dataset. A seção "Descrição do Dataset" está escrita em `report/secoes/dataset.tex`, para ser incluída pelo esqueleto do relatório (#24).

**Resultados** (`outputs/tables/`).
- `dataset_summary.csv`: 7087 testes, 13 clientes, 7 servidores, de 2025-08-01 00:02:31 a 2025-08-30 23:54:52 (UTC).
- `dataset_cleaning.csv`: 0 linhas descartadas; 7 testes com sentinela (5 sem download, 2 sem upload).
- `dataset_counts_client.csv`, `dataset_counts_server.csv`: testes por grupo, fração do total e valores válidos por variável. Clientes entre 461 (client04, 6,5%) e 664 (client10, 9,4%). Servidores 01–06 entre 536 e 579 (7,6%–8,2%); **server07 tem 3746 testes (52,9%)**.
- `dataset_counts_client_server.csv`: tabela cruzada. Todo cliente tem 249–343 testes com server07 e 22–65 com cada um dos outros.

**Decisões.**
- Unidades de trabalho: throughput em **Mbps** ($y_{\text{Mbps}} = y_{\text{bps}}/10^6$), RTT em **ms** ($r_{\text{ms}} = 10^3\,r_{\text{s}}$), perda como **fração** $p = \text{perda}_{\%}/100 \in [0,1]$. Justificativa: valores legíveis nas tabelas (0,3–933 Mbps; 2–398 ms) e hiperparâmetros das priors em escala razoável (em bps, $\beta$ da Gamma seria da ordem de $10^{-8}$); a fração é diretamente o $p$ da Binomial e o suporte da Beta, com $x_t = n_t\,p_t$.
- Sentinelas: $-1$ (e $-0{,}001$ s no RTT de download) marcam uma direção do teste que falhou e sempre aparecem juntos nas variáveis da mesma direção (download: throughput, RTT e perda; upload: throughput e RTT). Viram `NaN` só nessas variáveis; o resto da linha é mantido. Cada análise deve descartar `NaN` por variável: $n = 7082$ para download e perda, $n = 7085$ para upload.
- Qualquer outro valor fora do domínio (throughput ou RTT $\le 0$, perda fora de $[0,1]$), coluna ausente, valor nulo ou número de clientes/servidores diferente de 13/7 interrompe o pipeline com `DatasetError`.

**Ressalvas.**
- Desbalanceamento forte de servidores: estatísticas por cliente refletem sobretudo o server07. Relevante para a escolha dos grupos (#5).
- 42,5% dos RTTs de download são múltiplos exatos de 1 ms (contra 1,1% no upload): resolução mista da medição, pode aparecer como degraus no QQ plot (#9).
- 39,5% das frações de perda são menores que 0,0005 e viram 0 perdas com $n_t = 1000$ ao arredondar $x_t = n_t\,p_t$; 20,8% já são exatamente 0. Discutir na #10/#13.

### #1 — Montar pipeline reprodutível que grava figuras e tabelas (PR #26, 2026-12-09)

**O que foi feito.** `uv run ndt-pipeline` (módulo `src/ndt/pipeline.py`) lê `data/raw/ndt_tests_corrigido.csv`, apaga e recria `outputs/` e executa em ordem as etapas registradas em `STEPS`. Por enquanto a lista está vazia: cada issue seguinte (EDA, MLE, Bayes, LRT) acrescenta sua função. Se o CSV não existir, o comando termina com código 1 e mensagem dizendo onde o arquivo deveria estar.

**Decisões.**
- Tabelas são gravadas em `outputs/tables/<nome>.csv` (6 algarismos significativos) e figuras em `outputs/figures/<nome>.pdf`, sempre por `ctx.save_table` / `ctx.save_figure`, para que o relatório LaTeX inclua os arquivos diretamente.
- Os PDFs são gravados sem data de criação, de modo que duas execuções seguidas geram arquivos byte a byte iguais (verificado em `tests/test_pipeline.py`).
- Semente fixa `SEED = 20261220` em `ndt.pipeline`, a ser usada na divisão treino/teste (#11) e nas simulações (#19).

**Ressalvas.** A reprodutibilidade byte a byte vale para a mesma versão das bibliotecas (`uv.lock`); outra versão do matplotlib pode gerar PDFs com bytes diferentes, mas com o mesmo conteúdo.

### Preparação do repositório (PR #23, 2026-12-09, sem issue)

**O que foi feito.** Repositório criado com `uv`, Ruff e pytest. `docs/enunciado.md` traz a transcrição integral do PDF e do texto do Moodle e é a referência de escopo. Backlog criado nas issues #1–#24, em seis milestones (M1 10/12 a M6 19/12), antes do prazo de 20/12 às 23:59. Ainda não há código de análise nem números do relatório.

**Dataset.** `data/raw/ndt_tests_corrigido.csv`, 7087 testes. Colunas: `timestamp` (UTC), `download_throughput_bps`, `rtt_download_sec`, `upload_throughput_bps`, `rtt_upload_sec`, `packet_loss_percent`, `client`, `server`. Unidades no arquivo: throughput em bps, RTT em segundos, perda em percentual (a escolha das unidades de trabalho fica para a #2).

**Ressalvas.** O arquivo recebido se chama `ndt_tests_corrigido.csv`, diferente do `ndt_tests_tratado.csv` citado no enunciado; mencionar na seção "Descrição do Dataset".
