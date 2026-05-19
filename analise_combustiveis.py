"""
Projeto: Análise Exploratória de Dados (EDA) - Preços de Combustíveis em 2025
Autor: Assistente de Inteligência Artificial
Descrição: Script completo em Python para carregar, unir, tratar dados de combustíveis
           dos dois semestres de 2025, gerar estatísticas e gráficos para Gasolina.
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# Configuração de Estilo Visual Premium para os Gráficos
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['axes.labelsize'] = 12
plt.rcParams['xtick.labelsize'] = 10
plt.rcParams['ytick.labelsize'] = 10
plt.rcParams['figure.titlesize'] = 16

# Paleta de cores moderna (Coolors-like)
PALETTE_PRIMARY = "#2E86AB"   # Azul moderno
PALETTE_SECONDARY = "#F26419" # Laranja vibrante
PALETTE_ACCENT = "#86BBD8"    # Azul claro
PALETTE_DARK = "#333333"      # Cinza escuro para textos

def carregar_e_unir_dados():
    """
    Carrega os arquivos CSV do primeiro e segundo semestres de 2025
    tratando problemas comuns de encoding e separador.
    """
    print("\n" + "="*80)
    print("1. CARGA E UNIÃO DOS DADOS".center(80))
    print("="*80)
    
    arquivos = {
        "1º Semestre": "primeiro_semestre_2025.csv",
        "2º Semestre": "segundo_semestre_2025.csv"
    }
    
    dfs = []
    
    # Encodings mais comuns para dados da ANP / Governo Brasileiro
    encodings_para_tentar = ['utf-8', 'utf-8-sig', 'latin-1', 'iso-8859-1', 'cp1252']
    
    for semestre, arquivo in arquivos.items():
        if not os.path.exists(arquivo):
            raise FileNotFoundError(f"Arquivo '{arquivo}' não encontrado na raiz do projeto.")
        
        df_sem = None
        for encoding in encodings_para_tentar:
            try:
                # O separador nos arquivos ANP é tipicamente ';'
                # Lendo apenas as primeiras linhas para teste
                test_df = pd.read_csv(arquivo, sep=';', encoding=encoding, nrows=5)
                # Se não der erro, carrega o arquivo inteiro
                df_sem = pd.read_csv(arquivo, sep=';', encoding=encoding, low_memory=False)
                print(f"-> Sucesso ao carregar '{arquivo}' usando encoding: '{encoding}'")
                break
            except Exception:
                continue
        
        if df_sem is None:
            raise ValueError(f"Não foi possível ler o arquivo '{arquivo}' com nenhum dos encodings conhecidos.")
            
        # Adiciona coluna identificadora de semestre
        df_sem['Semestre_Origem'] = semestre
        dfs.append(df_sem)
        
    # Unir os dois DataFrames
    df_completo = pd.concat(dfs, ignore_index=True)
    print(f"\nUnião concluída com sucesso!")
    print(f"Total de linhas carregadas: {len(df_completo):,}")
    
    # Mostrar colunas disponíveis
    print("\nColunas originais disponíveis no DataFrame:")
    for col in df_completo.columns:
        print(f" - {col}")
        
    return df_completo

def limpar_e_tratar_dados(df):
    """
    Realiza a limpeza, filtros de Gasolina e conversões de tipos necessários.
    """
    print("\n" + "="*80)
    print("2. LIMPEZA E TRATAMENTO DOS DADOS".center(80))
    print("="*80)
    
    # 1. Filtrar apenas dados de GASOLINA
    # Nota: Vamos filtrar pelo produto exato 'GASOLINA' (excluindo 'GASOLINA ADITIVADA' se houver)
    # mas garantindo que seja feito de forma segura.
    if 'Produto' in df.columns:
        produtos_unicos = df['Produto'].unique()
        print(f"Produtos encontrados na base original: {list(produtos_unicos)}")
        
        df_gasolina = df[df['Produto'].str.upper() == 'GASOLINA'].copy()
        print(f"-> Filtrado apenas por GASOLINA. Linhas restantes: {len(df_gasolina):,}")
    else:
        raise KeyError("A coluna 'Produto' não foi encontrada no dataset.")
        
    # 2. Remover valores nulos em colunas essenciais
    colunas_essenciais = ['Valor de Venda', 'Estado - Sigla', 'Data da Coleta']
    for col in colunas_essenciais:
        if col not in df_gasolina.columns:
            raise KeyError(f"Coluna essencial '{col}' não está disponível.")
            
    nulos_antes = df_gasolina[colunas_essenciais].isnull().sum()
    print(f"\nValores nulos identificados antes do tratamento:")
    for col, count in nulos_antes.items():
        print(f" - {col}: {count:,} nulos")
        
    df_gasolina = df_gasolina.dropna(subset=colunas_essenciais)
    print("-> Linhas sem valores nulos em colunas essenciais removidas.")
    
    # 3. Conversão de tipos
    # Converter 'Valor de Venda' (ex: "6,29") para float
    # Em dados brasileiros, o separador decimal do CSV costuma ser vírgula
    df_gasolina['Valor de Venda'] = (
        df_gasolina['Valor de Venda']
        .astype(str)
        .str.replace('.', '', regex=False) # remove pontos de milhar se houver
        .str.replace(',', '.', regex=False) # substitui vírgula por ponto decimal
    )
    df_gasolina['Valor de Venda'] = pd.to_numeric(df_gasolina['Valor de Venda'], errors='coerce')
    
    # Converter 'Data da Coleta' para datetime
    df_gasolina['Data da Coleta'] = pd.to_datetime(df_gasolina['Data da Coleta'], format='%d/%m/%Y', errors='coerce')
    
    # Remover registros que falharam na conversão numérica ou de data
    df_gasolina = df_gasolina.dropna(subset=['Valor de Venda', 'Data da Coleta'])
    print(f"-> Conversões de tipo concluídas (Valor de Venda -> float, Data da Coleta -> datetime).")
    print(f"Total de registros de gasolina após tratamento completo: {len(df_gasolina):,}")
    
    return df_gasolina

def calcular_estatisticas(df):
    """
    Calcula e exibe as estatísticas descritivas solicitadas.
    """
    print("\n" + "="*80)
    print("3. ESTATÍSTICAS DESCRITIVAS GERAIS (GASOLINA)".center(80))
    print("="*80)
    
    precos = df['Valor de Venda']
    
    # Cálculos estatísticos básicos
    media = precos.mean()
    mediana = precos.median()
    desvio_padrao = precos.std()
    
    # Moda (pode haver mais de uma, pegaremos a primeira)
    modas = precos.mode()
    moda = modas[0] if not modas.empty else np.nan
    
    # Percentis principais
    p25 = precos.quantile(0.25)
    p50 = precos.quantile(0.50) # Equivalente à mediana
    p75 = precos.quantile(0.75)
    p90 = precos.quantile(0.90)
    p95 = precos.quantile(0.95)
    
    print(f"Média:            R$ {media:.3f}")
    print(f"Mediana:          R$ {mediana:.3f}")
    print(f"Moda:             R$ {moda:.3f}")
    print(f"Desvio Padrão:    R$ {desvio_padrao:.3f}")
    print("\nPercentis de Preço:")
    print(f" - 25% (Q1):       R$ {p25:.3f} (25% dos postos vendem abaixo deste preço)")
    print(f" - 50% (Q2):       R$ {p50:.3f} (Mediana)")
    print(f" - 75% (Q3):       R$ {p75:.3f} (75% dos postos vendem abaixo deste preço)")
    print(f" - 90%:            R$ {p90:.3f}")
    print(f" - 95%:            R$ {p95:.3f}")
    
    # Retorna estatísticas em um dicionário para relatórios subsequentes
    return {
        'media': media, 'mediana': mediana, 'moda': moda, 'std': desvio_padrao,
        'p25': p25, 'p50': p50, 'p75': p75, 'p90': p90, 'p95': p95
    }

def comparar_estados(df):
    """
    Analisa os preços por estado e exibe rankings.
    """
    print("\n" + "="*80)
    print("4. COMPARAÇÃO DE PREÇOS ENTRE ESTADOS (UF)".center(80))
    print("="*80)
    
    # Agrupar por estado
    estado_stats = df.groupby('Estado - Sigla')['Valor de Venda'].agg(
        Preco_Medio='mean',
        Preco_Mediano='median',
        Desvio_Padrao='std',
        Quantidade_Postos='count'
    ).reset_index()
    
    # Ordenar por preço médio
    estado_stats = estado_stats.sort_values(by='Preco_Medio').reset_index(drop=True)
    
    # Exibir tabela resumida
    print(estado_stats.to_string(index=False, formatters={
        'Preco_Medio': 'R$ {:.3f}'.format,
        'Preco_Mediano': 'R$ {:.3f}'.format,
        'Desvio_Padrao': 'R$ {:.3f}'.format,
        'Quantidade_Postos': '{:,}'.format
    }))
    
    # Estados com maior e menor preço médio
    estado_mais_barato = estado_stats.iloc[0]
    estado_mais_caro = estado_stats.iloc[-1]
    
    print("\nDestaques Estaduais:")
    print(f"-> Estado com MENOR preço médio: {estado_mais_barato['Estado - Sigla']} (R$ {estado_mais_barato['Preco_Medio']:.3f})")
    print(f"-> Estado com MAIOR preço médio: {estado_mais_caro['Estado - Sigla']} (R$ {estado_mais_caro['Preco_Medio']:.3f})")
    print(f"-> Diferença absoluta entre o mais caro e o mais barato: R$ {estado_mais_caro['Preco_Medio'] - estado_mais_barato['Preco_Medio']:.3f}")
    
    return estado_stats

def comparar_semestres(df):
    """
    Compara o comportamento dos preços entre o 1º e o 2º semestre.
    """
    print("\n" + "="*80)
    print("5. COMPARAÇÃO ENTRE SEMESTRES".center(80))
    print("="*80)
    
    # Agrupar pelo Semestre de Origem do arquivo
    semestre_stats = df.groupby('Semestre_Origem')['Valor de Venda'].agg(
        Preco_Medio='mean',
        Preco_Mediano='median',
        Desvio_Padrao='std',
        Preco_Minimo='min',
        Preco_Maximo='max',
        Contagem='count'
    )
    
    print(semestre_stats.to_string(formatters={
        'Preco_Medio': 'R$ {:.3f}'.format,
        'Preco_Mediano': 'R$ {:.3f}'.format,
        'Desvio_Padrao': 'R$ {:.3f}'.format,
        'Preco_Minimo': 'R$ {:.3f}'.format,
        'Preco_Maximo': 'R$ {:.3f}'.format,
        'Contagem': '{:,}'.format
    }))
    
    # Calcular variação percentual da média
    if "1º Semestre" in semestre_stats.index and "2º Semestre" in semestre_stats.index:
        m1 = semestre_stats.loc["1º Semestre", "Preco_Medio"]
        m2 = semestre_stats.loc["2º Semestre", "Preco_Medio"]
        variacao = ((m2 - m1) / m1) * 100
        direcao = "aumento" if variacao > 0 else "queda"
        print(f"\n-> Variação do Preço Médio entre semestres: {variacao:.2f}% de {direcao} (1º Sem para 2º Sem).")
    
    return semestre_stats

def gerar_e_salvar_graficos(df, estado_stats):
    """
    Gera os gráficos obrigatórios e salva na pasta 'graficos'.
    """
    print("\n" + "="*80)
    print("6. GERAÇÃO DE GRÁFICOS".center(80))
    print("="*80)
    
    pasta_graficos = 'graficos'
    os.makedirs(pasta_graficos, exist_ok=True)
    
    # --- Gráfico 1: Evolução Temporal dos Preços ---
    print("-> Gerando gráfico de linha: Evolução Temporal...")
    plt.figure(figsize=(12, 6))
    
    # Agrupar dados por semana para suavizar flutuações e tornar o gráfico legível
    df_tempo = df.groupby(pd.Grouper(key='Data da Coleta', freq='W'))['Valor de Venda'].agg(['mean', 'min', 'max']).reset_index()
    
    plt.plot(df_tempo['Data da Coleta'], df_tempo['mean'], color=PALETTE_PRIMARY, linewidth=2.5, label='Preço Médio Semanal')
    plt.fill_between(df_tempo['Data da Coleta'], df_tempo['min'], df_tempo['max'], color=PALETTE_PRIMARY, alpha=0.15, label='Intervalo Min-Max')
    
    plt.title('Evolução Temporal dos Preços da Gasolina no Brasil (2025)', fontsize=15, pad=15, color=PALETTE_DARK, weight='bold')
    plt.xlabel('Data da Coleta', fontsize=12, labelpad=10)
    plt.ylabel('Preço de Venda (R$/litro)', fontsize=12, labelpad=10)
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.legend(loc='upper left', frameon=True)
    plt.tight_layout()
    
    caminho_linha = os.path.join(pasta_graficos, 'evolucao_temporal.png')
    plt.savefig(caminho_linha, dpi=300)
    plt.close()
    
    # --- Gráfico 2: Gráfico de Barras Comparando Estados ---
    print("-> Gerando gráfico de barras: Comparativo por Estado...")
    plt.figure(figsize=(14, 8))
    
    # Ordenar estados por preço médio
    estado_stats_sorted = estado_stats.sort_values(by='Preco_Medio')
    
    # Criar gradiente de cores simples com base nos valores
    colors = sns.color_palette("Blues_r", n_colors=len(estado_stats_sorted))
    # Vamos reverter para que os mais caros tenham uma cor de alerta (ex: Laranja) ou simplesmente usar a paleta
    # Para destacar, usaremos uma paleta de azul escuro a claro
    
    sns.barplot(
        x='Preco_Medio',
        y='Estado - Sigla',
        data=estado_stats_sorted,
        hue='Estado - Sigla',
        palette='coolwarm',
        legend=False
    )
    
    # Adicionar linha da média nacional
    media_nacional = df['Valor de Venda'].mean()
    plt.axvline(media_nacional, color=PALETTE_SECONDARY, linestyle='--', linewidth=1.5, label=f'Média Nacional: R$ {media_nacional:.2f}')
    
    plt.title('Preço Médio da Gasolina por Estado - 2025', fontsize=15, pad=15, color=PALETTE_DARK, weight='bold')
    plt.xlabel('Preço Médio de Venda (R$/litro)', fontsize=12, labelpad=10)
    plt.ylabel('Estado (UF)', fontsize=12)
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.legend(loc='lower right')
    
    # Adicionar rótulos de valores nas barras para maior legibilidade
    for index, row in estado_stats_sorted.iterrows():
        plt.text(row['Preco_Medio'] + 0.05, index, f"R$ {row['Preco_Medio']:.2f}", 
                 va='center', ha='left', fontsize=9, color=PALETTE_DARK)
                 
    plt.xlim(0, estado_stats_sorted['Preco_Medio'].max() * 1.15)
    plt.tight_layout()
    
    caminho_barras = os.path.join(pasta_graficos, 'comparativo_estados.png')
    plt.savefig(caminho_barras, dpi=300)
    plt.close()
    
    # --- Gráfico 3: Histograma de Distribuição dos Preços ---
    print("-> Gerando histograma: Distribuição de Preço...")
    plt.figure(figsize=(12, 6))
    
    sns.histplot(
        data=df, 
        x='Valor de Venda', 
        kde=True, 
        color=PALETTE_PRIMARY, 
        bins=50, 
        alpha=0.6,
        line_kws={'linewidth': 2.5}
    )
    
    # Adicionar linhas indicadoras de Estatísticas no Histograma
    plt.axvline(df['Valor de Venda'].mean(), color=PALETTE_SECONDARY, linestyle='-', linewidth=2, label=f"Média: R$ {df['Valor de Venda'].mean():.2f}")
    plt.axvline(df['Valor de Venda'].median(), color='green', linestyle='--', linewidth=2, label=f"Mediana: R$ {df['Valor de Venda'].median():.2f}")
    
    plt.title('Distribuição de Preços da Gasolina no Brasil - 2025', fontsize=15, pad=15, color=PALETTE_DARK, weight='bold')
    plt.xlabel('Preço de Venda (R$/litro)', fontsize=12, labelpad=10)
    plt.ylabel('Frequência (Quantidade de Registros)', fontsize=12, labelpad=10)
    plt.legend(frameon=True)
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.tight_layout()
    
    caminho_hist = os.path.join(pasta_graficos, 'distribuicao_precos.png')
    plt.savefig(caminho_hist, dpi=300)
    plt.close()
    
    print(f"\n[OK] Todos os gráficos foram salvos na pasta '{pasta_graficos}' com sucesso!")

def gerar_conclusoes(stats, estado_stats, semestre_stats):
    """
    Exibe um relatório completo de conclusões de forma automática
    baseado nos números reais encontrados nos dados.
    """
    print("\n" + "="*80)
    print("7. CONCLUSÕES AUTOMÁTICAS E INSIGHTS".center(80))
    print("="*80)
    
    m1 = semestre_stats.loc["1º Semestre", "Preco_Medio"]
    m2 = semestre_stats.loc["2º Semestre", "Preco_Medio"]
    variacao = ((m2 - m1) / m1) * 100
    direcao = "aumento" if variacao > 0 else "queda"
    
    estado_stats_sorted = estado_stats.sort_values(by='Preco_Medio')
    est_mais_barato = estado_stats_sorted.iloc[0]['Estado - Sigla']
    val_mais_barato = estado_stats_sorted.iloc[0]['Preco_Medio']
    
    est_mais_caro = estado_stats_sorted.iloc[-1]['Estado - Sigla']
    val_mais_caro = estado_stats_sorted.iloc[-1]['Preco_Medio']
    
    diff_abs = val_mais_caro - val_mais_barato
    
    conclusoes = f"""
* COMPORTAMENTO DO PREÇO MÉDIO NACIONAL:
  - O preço médio de venda da gasolina no Brasil em 2025 foi de R$ {stats['media']:.2f} por litro.
  - A mediana de R$ {stats['mediana']:.2f} mostra que metade das coletas de preços registrou valores abaixo desse limiar.
  - O preço mais comum praticado nos postos (moda) foi de R$ {stats['moda']:.2f}.
  - O desvio padrão de R$ {stats['std']:.3f} indica uma dispersão moderada nos preços em nível nacional.

* DISPARIDADE REGIONAL / ESTADUAL:
  - O estado com a gasolina mais barata em média foi {est_mais_barato}, com valor médio de R$ {val_mais_barato:.2f}.
  - O estado com a gasolina mais cara em média foi {est_mais_caro}, com valor médio de R$ {val_mais_caro:.2f}.
  - Há uma grande diferença de R$ {diff_abs:.2f} por litro entre a média do estado mais caro e do mais barato, indicando forte influência de fatores regionais (ICMS, custos logísticos e concorrência local).

* EVOLUÇÃO SEMESTRAL (COMPARAÇÃO TEMPORAL):
  - No 1º Semestre de 2025, o preço médio registrado foi de R$ {m1:.2f}.
  - No 2º Semestre de 2025, o preço médio registrado foi de R$ {m2:.2f}.
  - Houve uma {direcao} de {abs(variacao):.2f}% no preço médio da gasolina do primeiro para o segundo semestre.
  - Essa variação semestral indica a tendência macroeconômica do mercado de combustíveis ao longo do ano.
"""
    print(conclusoes)
    
    # Salva relatório em formato txt para conveniência
    with open("conclusoes_analise.txt", "w", encoding="utf-8") as f:
        f.write("RELATÓRIO DE CONCLUSÕES - PREÇO DA GASOLINA 2025\n")
        f.write("="*50 + "\n")
        f.write(conclusoes)
    print("-> Relatório de conclusões também salvo em 'conclusoes_analise.txt'")

def main():
    try:
        # 1. Carregar dados
        df_completo = carregar_e_unir_dados()
        
        # 2. Limpar e tratar
        df_tratado = limpar_e_tratar_dados(df_completo)
        
        # Salvar CSV tratado conforme requisito
        print("\nSalvando DataFrame tratado em 'dados_tratados.csv'...")
        df_tratado.to_csv('dados_tratados.csv', sep=';', encoding='utf-8-sig', index=False)
        print("-> Arquivo 'dados_tratados.csv' salvo com sucesso na raiz do projeto!")
        
        # 3. Estatísticas descritivas
        stats = calcular_estatisticas(df_tratado)
        
        # 4. Comparar estados
        estado_stats = comparar_estados(df_tratado)
        
        # 5. Comparar semestres
        semestre_stats = comparar_semestres(df_tratado)
        
        # 6. Gerar e salvar gráficos
        gerar_e_salvar_graficos(df_tratado, estado_stats)
        
        # 7. Exibir e exportar conclusões
        gerar_conclusoes(stats, estado_stats, semestre_stats)
        
        print("\n" + "="*80)
        print("PROJETO EXECUTADO E PROCESSADO COM SUCESSO!".center(80))
        print("="*80 + "\n")
        
    except Exception as e:
        print(f"\n[ERRO] Ocorreu um problema durante a execução do pipeline: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
