# Enunciado do projeto — resumo de referência

COE241 / COS868, 2º semestre de 2026, Profa. Rosa Maria Meri Leão. Resumo fiel do PDF `projeto_completo.pdf` para consulta durante o trabalho. Em caso de dúvida, vale o PDF.

## Dados

- M-Lab NDT, subconjunto fornecido. O enunciado cita `ndt_tests_tratado.csv`; o arquivo recebido é `ndt_tests_corrigido.csv` (7087 testes, agosto de 2025).
- Colunas: `timestamp`, `download_throughput_bps`, `rtt_download_sec`, `upload_throughput_bps`, `rtt_upload_sec`, `packet_loss_percent`, `client`, `server`.
- 13 clientes e 7 servidores.

## Parte 1

### 3.1 Análise exploratória

- Média, mediana, variância, desvio padrão e quantis selecionados (ex.: 0,9; 0,99), **justificando** os quantis escolhidos (cauda da latência).
- Para cada variável (throughput, RTT, perda), **por cliente e por servidor**. Tabelas de resumo e comentário das diferenças.
- Selecionar **dois clientes** ou **um cliente e um servidor** com comportamento distinto ou interessante.
- Para eles: histograma, boxplot e scatter plot (par de variáveis relevante), com comentários.
- Definir modelo paramétrico candidato para as cinco variáveis: throughput up/down, RTT up/down, perda.

### 3.2 MLE

- Definir θ̂_MLE de cada modelo e apresentar valores numéricos.
- Diagnóstico: (1) histograma + densidade/pmf ajustada; (2) QQ plot contra o modelo ajustado.

### 3.3 Inferência bayesiana

- Prior conjugada por modelo, com justificativa dos hiperparâmetros (não informativa, fracamente informativa).
- Likelihood, parâmetros da posterior.
- Divisão treino/teste (sugestão 70/30). Preditiva posterior: equação, E[R_novo | r]. Comparar média e variância preditivas com média e variância reais do teste.
- Comparar E[θ | r] com θ̂_MLE e discutir o efeito da prior.

### 4. Modelos sugeridos

**Normal–Normal (RTT)**, σ² conhecida = σ̂²_MLE:

- r_i | µ ~ N(µ, σ²); µ ~ N(µ₀, τ₀²)
- τ_n² = (1/τ₀² + n/σ²)⁻¹; µ_n = τ_n² (µ₀/τ₀² + n r̄/σ²)
- R_novo | r ~ N(µ_n, σ² + τ_n²)

**Beta–Binomial (perda)**, n_t fixo (sugestão 1000), valor apresentado no relatório:

- X_t | p ~ Bin(n_t, p); p ~ Beta(a₀, b₀)
- a_n = a₀ + x_tot; b_n = b₀ + (n_tot − x_tot)
- P(X_novo = k | D) = C(n⋆, k) B(a_n + k, b_n + n⋆ − k) / B(a_n, b_n)
- E[X_novo] = n⋆ a_n/(a_n+b_n); Var[X_novo] = n⋆ a_n b_n (a_n+b_n+n⋆) / ((a_n+b_n)² (a_n+b_n+1)); E[X_novo/n⋆] = a_n/(a_n+b_n)

**Gamma–Gamma (throughput)**, shape k conhecido = k̂_MLE, rate β:

- y_i | β ~ Gamma(k, β), f(y) = β^k y^(k−1) e^(−βy) / Γ(k); β ~ Gamma(a₀, b₀)
- a_n = a₀ + n k; b_n = b₀ + Σ y_i; E[β|y] = a_n/b_n; Var[β|y] = a_n/b_n²
- Preditiva: Beta-prime escalada, p(y) = Γ(k+a_n)/(Γ(k)Γ(a_n)) · (1/b_n) (y/b_n)^(k−1) (1 + y/b_n)^(−(k+a_n))
- E[Y_novo] = k b_n/(a_n − 1), a_n > 1; Var[Y_novo] = k (k + a_n − 1) b_n² / ((a_n − 1)² (a_n − 2)), a_n > 2

### 5. Estrutura do relatório (Parte 1)

1. Introdução: objetivo, análises, hipóteses iniciais.
2. Descrição do dataset: variáveis, unidades, intervalo de coleta, pré-processamento.
3. EDA: estatísticas (com comentário dos quantis), gráficos, justificativa dos modelos.
4. Modelagem e inferência: MLE (parametrização, θ̂, diagnóstico) e Bayes (prior, posterior, preditiva com fórmula, média e variância).
5. Discussão e conclusão: MLE vs Bayes (efeito da prior), previsão vs teste, limitações.
6. Uso de ferramentas de IA e link para o código.

## Parte 2 — Teste de hipótese

- Selecionar **dois clientes** ou **dois servidores** distintos, justificando pela EDA.
- Dois LRTs: throughput e RTT.

**6.1 Gamma (throughput)**, k conhecido (MLE): H0: β_A = β_B vs H1: β_A ≠ β_B.

- Calcular a verossimilhança sob H0 e sob H1.
- Mostrar que −2 log Λ = 2k [n_A log(Ȳ/Ȳ_A) + n_B log(Ȳ/Ȳ_B)].
- Calcular W_obs, quantil χ²₁,₁₋α (α = 0,05) e decidir.

**6.2 Normal (RTT)**, σ² conhecida (MLE): H0: µ_A = µ_B vs H1: µ_A ≠ µ_B.

- Calcular a verossimilhança sob H0 e sob H1.
- Mostrar que W = (1/σ²) · n_A n_B/(n_A + n_B) · (Ȳ_A − Ȳ_B)².
- Calcular W_obs, quantil crítico e decidir.

### 6.3 Estrutura do relatório (Parte 2)

1. Teste de hipótese: respostas aos itens.
2. Discussão e conclusão: interpretação, limitações.
3. Uso de ferramentas de IA e link para o código.

## Material da disciplina

Repositório `bepo7/Probest`, pasta `estatistica/src/`: 04 (Bayes contínuo e conjugadas), 05 (MAP e escolha de priors), 06 (MLE), 10 (GLRT e Wilks), 16 (formulário MLE).
