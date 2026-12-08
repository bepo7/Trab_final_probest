# Vocabulário do domínio

Um termo por seção. Diz o que é e, quando há confusão comum, o que **não** é.

## Teste NDT

Uma medição do M-Lab (Network Diagnostic Tool) entre um cliente e um servidor, numa data e hora. Cada linha do dataset é um teste. Não é uma sessão do usuário nem uma média diária.

## Cliente / Servidor

Pontas de um teste: 13 clientes (`client01`–`client13`) e 7 servidores (`server01`–`server07`). O `server07` concentra cerca de metade dos testes, então comparações entre servidores precisam considerar tamanhos de amostra diferentes. Um "grupo" é o conjunto de testes de um cliente ou de um servidor.

## Throughput

Vazão de download ou upload, medida em bits por segundo no arquivo. Positiva e assimétrica; candidata a Gamma. Não é a capacidade contratada do link.

## RTT

Round-trip time, tempo de ida e volta em segundos, medido separadamente nos testes de download e de upload. Candidato a Normal (modelo sugerido pelo enunciado) mesmo sendo positivo e com cauda; essa limitação deve ser discutida.

## Fração de perda

Percentual de pacotes perdidos no teste (`packet_loss_percent`, de 0 a 100). Divide-se por 100 para virar a proporção `p`. Cerca de 21% dos testes têm perda zero.

## n_t (pacotes por teste)

Número fixo de pacotes assumido por teste para transformar a fração de perda em contagem `x_t = round(n_t · p_t)` e usar a Binomial. O enunciado sugere `n_t = 1000`. É uma suposição de modelagem, não um dado medido.

## θ̂_MLE

Estimador de máxima verossimilhança: valor do parâmetro que maximiza a verossimilhança dos dados. Na Normal, a variância MLE divide por `n`, não é a variância amostral `s²` (que divide por `n−1`).

## Shape k / rate β (Gamma)

Parametrização usada no enunciado: densidade `β^k y^(k−1) e^(−βy) / Γ(k)`, média `k/β`. A SciPy usa `scale = 1/β`, não a taxa.

## Prior conjugada

Prior cuja posterior é da mesma família. Pares usados: Normal–Normal (média do RTT, variância conhecida), Beta–Binomial (perda), Gamma–Gamma (rate do throughput, shape conhecido).

## Posterior predictive

Distribuição de uma nova observação dados os dados de treino, integrando sobre a incerteza do parâmetro. Não é a likelihood avaliada na média da posterior: a variância preditiva é maior.

## Treino / Teste

Divisão 70/30 dos dados: o treino calcula a posterior, o teste é comparado com a preditiva. A regra de divisão (cronológica ou aleatória com semente) é decidida e justificada na issue de divisão.

## LRT (teste da razão de verossimilhança)

Teste de `H0` (mesmo parâmetro nos dois grupos) contra `H1` (parâmetros diferentes) usando `W = −2 log Λ`, aproximadamente χ²₁ sob `H0`. Não é o teste t: aqui `k` (Gamma) e `σ²` (Normal) são tratados como conhecidos e vêm do MLE.
