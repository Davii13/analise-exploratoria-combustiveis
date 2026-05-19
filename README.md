# Análise Exploratória de Dados (EDA) - Preços de Combustíveis no Brasil (2025)

Este projeto realiza uma Análise Exploratória de Dados (EDA) completa sobre a evolução dos preços da gasolina comercializada no Brasil no decorrer de 2025. Utiliza os dados históricos divididos entre o primeiro e segundo semestres obtidos a partir dos relatórios de preços de combustíveis automotivos.

---

## 📋 Funcionalidades do Script

O script principal `analise_combustiveis.py` executa de ponta a ponta as seguintes operações:
1. **Carga robusta**: Carrega ambos os arquivos CSV resolvendo possíveis problemas de delimitador e decodificando de forma inteligente os arquivos (tratamento de encodings como UTF-8, Latin-1, cp1252).
2. **União dos semestres**: Junta a base de dados do primeiro e segundo semestres em um único DataFrame Pandas indexado de forma consistente.
3. **Filtro específico**: Seleciona unicamente os dados relativos ao produto **GASOLINA**.
4. **Limpeza e Conversão**:
   - Remove valores nulos nos campos fundamentais (`Valor de Venda`, `Estado - Sigla`, `Data da Coleta`).
   - Corrige e formata a coluna de preço (`Valor de Venda`) ajustando a separação decimal (vírgula brasileira para ponto flutuante).
   - Formata a coluna temporal (`Data da Coleta`) para o tipo Date/Datetime.
5. **Cálculos Estatísticos**:
   - Medidas de Tendência Central: Média, Mediana e Moda.
   - Medidas de Dispersão: Desvio Padrão.
   - Divisões da amostra: Percentis (25%, 50%, 75%, 90% e 95%).
6. **Comparativos Regionais**:
   - Agrupamento e cálculo de preço médio estadual (UF).
   - Destaque dos estados com maior e menor preço médio de venda.
7. **Comparativo Temporal**:
   - Comparação das médias e comportamentos do preço entre o 1º e o 2º semestre de 2025 com cálculo da variação percentual.
8. **Visualizações**:
   - Salva automaticamente gráficos em alta definição na pasta `graficos/` (`evolucao_temporal.png`, `comparativo_estados.png`, `distribuicao_precos.png`).
9. **Exportação de Dados Tratados**:
   - Gera o arquivo `dados_tratados.csv` contendo apenas os dados limpos e tipados da Gasolina prontos para novos modelos.
10. **Conclusões**:
    - Gera conclusões e insights de maneira dinâmica no console e também exporta para `conclusoes_analise.txt`.

---

## 🛠️ Requisitos de Instalação (Local)

Para rodar o script no VS Code ou terminal local, certifique-se de ter o Python 3 instalado. Em seguida, siga os passos abaixo:

1. Abra o terminal na pasta raiz do projeto.
2. Crie e ative um ambiente virtual (opcional, porém recomendado):
   ```bash
   python -m venv venv
   # No Windows (PowerShell):
   .\venv\Scripts\Activate.ps1
   # No macOS/Linux:
   source venv/bin/activate
   ```
3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

---

## 🚀 Como Executar

### 1. No VS Code / Terminal
Para iniciar a execução, rode o comando:
```bash
python analise_combustiveis.py
```
Isso imprimirá os resultados da análise diretamente no console e gerará a pasta `graficos/` e os arquivos `dados_tratados.csv` e `conclusoes_analise.txt`.

### 2. No Google Colab
Se deseja executar esta análise em um ambiente de Notebook do Google Colab:
1. Abra o [Google Colab](https://colab.research.google.com/).
2. Crie um novo notebook.
3. Carregue os arquivos `primeiro_semestre_2025.csv` e `segundo_semestre_2025.csv` na raiz do ambiente de arquivos temporários do Colab (barra lateral esquerda -> ícone de pasta -> botão Fazer Upload).
4. Copie todo o código do script `analise_combustiveis.py` para uma célula e execute.
5. Os gráficos e a tabela tratada gerada estarão disponíveis para download na barra lateral de arquivos.

---

## 📊 Gráficos Gerados

Abaixo está o detalhamento de cada uma das visualizações exportadas:

* **Evolução Temporal dos Preços (`evolucao_temporal.png`)**: Mostra como o preço médio semanal da gasolina oscilou no Brasil ao longo do ano, com um sombreado mostrando o intervalo mínimo e máximo de venda registrado.
* **Preço Médio por Estado (`comparativo_estados.png`)**: Gráfico de barras horizontal ordenado que permite comparar diretamente a Gasolina entre todas as UFs brasileiras, com indicação visual da Média Nacional.
* **Distribuição de Preços (`distribuicao_precos.png`)**: Histograma com curva de densidade estimada (KDE) para ver graficamente a concentração dos valores praticados nas bombas de combustível e as linhas de média e mediana nacionais.

---

## 📁 Estrutura de Arquivos

```text
├── primeiro_semestre_2025.csv      # Dados brutos de entrada do 1º Sem
├── segundo_semestre_2025.csv       # Dados brutos de entrada do 2º Sem
├── requirements.txt                # Dependências python
├── README.md                       # Instruções do projeto (este arquivo)
├── analise_combustiveis.py         # Script principal de execução da EDA
│
├── dados_tratados.csv              # [GERADO] Base tratada e filtrada (GASOLINA)
├── conclusoes_analise.txt          # [GERADO] Resumo textual de conclusões e insights
└── graficos/                       # [GERADO] Pasta com os gráficos PNG
    ├── evolucao_temporal.png
    ├── comparativo_estados.png
    └── distribuicao_precos.png
```
