import pandas as pd
import numpy as np
import math
import os


N_ANEIS = 4                         # Número de anéis (12, 11, 10, 9, 8, 6, 4)
PESO_EMERGIDO = 11.7                # Peso da estrutura registado para este ensaio

# Caminhos dos ficheiros
FICHEIRO_ENTRADA = "dados_laboratorio.ods"  
FICHEIRO_SAIDA_XLSX = "resultados_finais_incertezas.xlsx"
FICHEIRO_SAIDA_CSV = "resultados_para_sheets.csv"


RESOLUCAO_BALANCA = 0.1              
FATOR_CONVERSAO_N = 100.0             

VOL_POR_GOTA = 0.05                   
INCERTEZA_REL_CONC = 0.102            

COMPRIMENTOS_PADRAO = {
    12: 6.406283, 11: 5.652300, 10: 4.961150, 9: 4.332832,
    8: 3.767345, 6: 2.824867, 4: 2.133717
}
INCERTEZA_REL_L = 0.01                

PADRAO_GOTAS = list(range(0, 41, 5)) + list(range(50, 101, 10))

print(f"A ler o ficheiro: {FICHEIRO_ENTRADA}...")

extensao = os.path.splitext(FICHEIRO_ENTRADA)[-1].lower()
engine = "odf" if extensao == ".ods" else None

try:
    df_calc = pd.read_excel(FICHEIRO_ENTRADA, usecols="A:D", nrows=15, header=None, engine=engine)
except Exception as e:
    print(f"\n[ERRO] Não foi possível ler o ficheiro: {e}")
    exit()

df_calc.columns = ['med_1', 'med_2', 'med_3', 'med_4']

for col in df_calc.columns:
    if df_calc[col].dtype == 'object':
        df_calc[col] = df_calc[col].astype(str).str.replace(',', '.').astype(float)

df_calc['gotas'] = PADRAO_GOTAS

L = COMPRIMENTOS_PADRAO[N_ANEIS]
delta_L = L * INCERTEZA_REL_L
u_B_balanca = (RESOLUCAO_BALANCA / (2 * math.sqrt(3))) / FATOR_CONVERSAO_N
F_peso = PESO_EMERGIDO / FATOR_CONVERSAO_N
delta_F_peso = u_B_balanca

tabela_final = []

for _, linha in df_calc.iterrows():
    gotas = int(linha['gotas'])
    medicoes = [linha['med_1'], linha['med_2'], linha['med_3'], linha['med_4']]
    
    C = gotas * VOL_POR_GOTA
    delta_C = C * INCERTEZA_REL_CONC if gotas > 0 else 0.0
    
    med_avg = np.mean(medicoes)
    F_pico = med_avg / FATOR_CONVERSAO_N
    
    desvio_padrao = np.std(medicoes, ddof=1) if np.std(medicoes) > 0 else 0.0
    u_A_pico = (desvio_padrao / math.sqrt(4)) / FATOR_CONVERSAO_N
    
    delta_F_pico = math.sqrt(u_A_pico**2 + u_B_balanca**2)
    F_tensao = F_pico - F_peso
    delta_F_tensao = math.sqrt(delta_F_pico**2 + delta_F_peso**2)
    
    tabela_final.append({
        'Gotas': gotas,
        'Concentração (mL/L)': round(C, 4),
        'Incerteza Conc (±)': round(delta_C, 4),
        'Comprimento L (m)': round(L, 6),
        'Incerteza L (±)': round(delta_L, 6),
        'Força Tensão F_tensao (N)': round(F_tensao, 5),
        'Incerteza Força (±)': round(delta_F_tensao, 5)
    })

df_output = pd.DataFrame(tabela_final)


df_output.to_csv(FICHEIRO_SAIDA_CSV, index=False, sep=';', decimal=',')


with pd.ExcelWriter(FICHEIRO_SAIDA_XLSX, engine='openpyxl') as writer:
    df_output.to_excel(writer, index=False, sheet_name='Resultados')
    
    
    workbook  = writer.book
    worksheet = writer.sheets['Resultados']
    
    for row in range(2, len(df_output) + 2):
        worksheet[f'B{row}'].number_format = '0.0000'
        worksheet[f'C{row}'].number_format = '0.0000'
        worksheet[f'D{row}'].number_format = '0.000000'
        worksheet[f'E{row}'].number_format = '0.000000'
        worksheet[f'F{row}'].number_format = '0.00000'
        worksheet[f'G{row}'].number_format = '0.00000'

print("\n" + "="*80)
print(" ¡PROCESSAMENTO AUTOMÁTICO CONCLUÍDO COM SUCESSO!")
print("="*80)
print(f"1. Ficheiro Excel gerado: {FICHEIRO_SAIDA_XLSX}")
print(f"2. Ficheiro CSV (Padrão PT-BR com vírgulas) gerado: {FICHEIRO_SAIDA_CSV}")
print("="*80)