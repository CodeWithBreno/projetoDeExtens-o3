"""
PEX III - Script de Coleta de Leads B2B (Data Engineering)
==========================================================
Este script conecta à API do Google Places para prospectar estabelecimentos
(cafeterias, padarias, restaurantes, eventos) em uma região definida.

Justificativa metodológica: A coleta automatizada via API permite escalar
a prospecção que antes era manual, garantindo padronização dos dados
e possibilidade de reprodutibilidade para análises futuras.
"""

import os
import time
import random
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv

# Carrega variáveis do .env - evita expor a API Key no código (boa prática de segurança)
load_dotenv()

# =============================================================================
# CONFIGURAÇÕES - Defina a região de interesse da empresa
# =============================================================================
# Coordenadas centrais: exemplo com São Paulo (customize para sua região)
LATITUDE_CENTRO = -23.5505
LONGITUDE_CENTRO = -46.6333
RAIO_METROS = 5000  # 5 km - raio de distribuição viável para a empresa

# Palavras-chave alinhadas ao perfil de clientes B2B (pontos que vendem alimentação)
PALAVRAS_CHAVE = ["cafeteria", "padaria", "restaurante", "eventos"]

# URL da API Google Places (Nearby Search - Legacy) - suporta busca por keyword
# Documentação: https://developers.google.com/maps/documentation/places/web-service/search-nearby
URL_GOOGLE_PLACES = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"


def coletar_via_api(api_key: str) -> pd.DataFrame:
    """
    Coleta dados reais da API do Google Places.
    
    Utilizamos o Nearby Search pois permite filtrar por localização + keyword,
    ideal para encontrar estabelecimentos específicos em uma área geográfica.
    """
    todos_place_ids = set()  # Evita duplicatas - mesmo lugar pode aparecer em buscas diferentes
    registros = []
    
    for keyword in PALAVRAS_CHAVE:
        # Parâmetros obrigatórios: location (lat,lng), radius (metros), key
        # keyword: busca estabelecimentos que contenham o termo
        params = {
            "location": f"{LATITUDE_CENTRO},{LONGITUDE_CENTRO}",
            "radius": RAIO_METROS,
            "keyword": keyword,
            "key": api_key,
            "language": "pt-BR",
        }
        
        # A API retorna no máximo 20 resultados por página; next_page_token para mais
        has_next = True
        while has_next:
            response = requests.get(URL_GOOGLE_PLACES, params=params, timeout=10)
            data = response.json()
            
            if data.get("status") != "OK" and data.get("status") != "ZERO_RESULTS":
                raise Exception(f"Erro na API Google Places: {data.get('status')} - {data.get('error_message', '')}")
            
            for place in data.get("results", []):
                place_id = place.get("place_id")
                if place_id in todos_place_ids:
                    continue
                todos_place_ids.add(place_id)
                
                # Extração dos campos relevantes para análise de leads
                # rating e user_ratings_total podem não existir (estabelecimento novo)
                lat = place.get("geometry", {}).get("location", {}).get("lat")
                lng = place.get("geometry", {}).get("location", {}).get("lng")
                
                registros.append({
                    "nome": place.get("name", ""),
                    "endereco": place.get("vicinity", place.get("formatted_address", "")),
                    "rating": place.get("rating"),  # Pode ser None
                    "total_avaliacoes": place.get("user_ratings_total"),
                    "latitude": lat,
                    "longitude": lng,
                    "keyword_encontrado": keyword,
                })
            
            # Paginação - aguarda antes de usar next_page_token (exigência da API)
            next_token = data.get("next_page_token")
            if next_token:
                time.sleep(2)  # Evita rate limit
                params = {"pagetoken": next_token, "key": api_key}
            else:
                has_next = False
        
        time.sleep(0.5)  # Respeito ao rate limit entre keywords
    
    return pd.DataFrame(registros)


def gerar_dados_ficticios() -> pd.DataFrame:
    """
    Gera dados fictícios realistas quando a API Key não está disponível.
    
    Útil para: desenvolvimento, testes do pipeline e demonstração do PEX
    sem custos de API. Os dados simulam distribuição típica de ratings
    e avaliações em estabelecimentos de alimentação.
    """
    random.seed(42)  # Reprodutibilidade para relatório acadêmico
    
    # Nomes realistas de estabelecimentos na região
    nomes_cafe = ["Café do Centro", "Bistrô da Praça", "Espresso Bar", "Café com Prosa", "Brew House"]
    nomes_padaria = ["Padaria Pão Quente", "Forninho da Vila", "Pão de Ló", "Padaria Real", "Cantinho do Pão"]
    nomes_rest = ["Restaurante Sabor & Arte", "Cantina do Zé", "Sabor da Terra", "Casa da Comida", "Mesa Farta"]
    nomes_eventos = ["Buffet Celebração", "Eventos & Sabores", "Buffet Festa", "Catering Premium", "Casamento do Sabor"]
    
    todos_nomes = nomes_cafe + nomes_padaria + nomes_rest + nomes_eventos
    keywords = ["cafeteria"] * 5 + ["padaria"] * 5 + ["restaurante"] * 5 + ["eventos"] * 5
    
    # Centro em São Paulo - pontos dispersos no raio
    base_lat, base_lng = LATITUDE_CENTRO, LONGITUDE_CENTRO
    
    ruas = ["Rua das Flores", "Av. Paulista", "Rua Augusta", "Rua Consolação", "Rua Oscar Freire",
            "Rua Bela Cintra", "Rua Haddock Lobo", "Al. Santos", "Rua da Consolação", "Rua Pamplona",
            "Rua Vergueiro", "Rua Funchal", "Rua Oscar Freire", "Rua Bento Freitas", "Rua Groenlândia"]
    
    registros = []
    for i, (nome, keyword) in enumerate(zip(todos_nomes, keywords)):
        # Dispersão: ±0.05 graus (~5km) em lat/lng
        lat = base_lat + random.uniform(-0.04, 0.04)
        lng = base_lng + random.uniform(-0.04, 0.04)
        
        # Distribuição realista: maioria entre 3.5 e 4.8; poucos abaixo de 3.0
        if random.random() < 0.15:  # 15% com rating baixo (oportunidade)
            rating = round(random.uniform(2.5, 3.2), 1)
        else:
            rating = round(random.uniform(3.8, 4.9), 1)
        
        # Poucas avaliações = estabelecimento menor/novo (potencial parceiro)
        total_avaliacoes = random.choice([5, 12, 28, 45, 120, 350, 890, 2100])
        
        numero = random.randint(100, 2500)
        registros.append({
            "nome": nome,
            "endereco": f"{ruas[i % len(ruas)]}, {numero} - São Paulo, SP",
            "rating": rating,
            "total_avaliacoes": total_avaliacoes,
            "latitude": round(lat, 6),
            "longitude": round(lng, 6),
            "keyword_encontrado": keyword,
        })
    
    return pd.DataFrame(registros)


def main():
    """
    Fluxo principal: tenta API real; se falhar, usa dados fictícios.
    Salva em data/raw/ para preservar dados brutos (princípio de Data Engineering).
    """
    # Garante que o diretório de saída existe
    dir_saida = Path(__file__).resolve().parent.parent / "data" / "raw"
    dir_saida.mkdir(parents=True, exist_ok=True)
    arquivo_saida = dir_saida / "leads_brutos.csv"
    
    api_key = os.getenv("GOOGLE_PLACES_API_KEY", "").strip()
    
    if api_key:
        print("Coletando dados via API Google Places...")
        try:
            df = coletar_via_api(api_key)
            print(f"  -> {len(df)} estabelecimentos encontrados.")
        except Exception as e:
            print(f"  -> Erro na API: {e}")
            print("  -> Usando dados fictícios para continuar o pipeline.")
            df = gerar_dados_ficticios()
    else:
        print("API Key não configurada (.env ou GOOGLE_PLACES_API_KEY).")
        print("Usando dados fictícios para teste do pipeline.")
        df = gerar_dados_ficticios()
    
    # Salva dados brutos - sem alteração, para rastreabilidade
    df.to_csv(arquivo_saida, index=False, encoding="utf-8-sig")
    print(f"Dados salvos em: {arquivo_saida}")


if __name__ == "__main__":
    main()
