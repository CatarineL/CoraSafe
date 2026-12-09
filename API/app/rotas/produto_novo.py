import ast
from datetime import datetime
import json
from typing import Optional
from PIL import Image
from fastapi import Depends, FastAPI, Form, HTTPException, UploadFile
import numpy as np
import cv2
from pydantic import BaseModel
import pytesseract as pyt
import re
import unicodedata as uni
from sqlalchemy import Boolean, DateTime, Integer, create_engine, Column, String
from sqlalchemy.orm import Session, declarative_base, sessionmaker
from matplotlib import pyplot as plt
from sqlalchemy import null
import os
from google import genai
from google.genai.errors import ServerError
from ultralytics import YOLO
from fastapi import APIRouter, Depends, HTTPException
from rapidfuzz import process,fuzz
from spellchecker import SpellChecker
import unicodedata as uni
import pyphen
import math
from typing import Tuple, Union
import cv2
import numpy as np
from deskew import determine_skew

#configuração da rota
rotaProdutoNovo = APIRouter()

modelo = YOLO('C:/Users/catar/runs/detect/train-5/weights/best.pt')

client = genai.Client()


DATABASE_URL = ""

#conexão
engine = create_engine(DATABASE_URL)

#sessão
SessionLocal = sessionmaker(bind=engine)

Base_Produto = declarative_base()

class Produto(Base_Produto):
    __tablename__ = "produto"

    idProduto = Column("idproduto", Integer, primary_key=True)
    idUsuario_fk = Column("idusuario_fk", Integer)
    idISFL_fk = Column("idisfl_fk", Integer)
    nomeProduto = Column("nomeproduto", String)
    validadeProduto = Column("validadeproduto", String)
    statusProduto = Column("statusproduto", Boolean)
    dataConsumo = Column("dataconsumo", DateTime)

class ProdutoSchemaUserComum(BaseModel):
    idUsuario_fk: int
    nomeProduto: Optional[str] = None 
    validadeProduto: Optional[str] = None  
    statusProduto: Optional[bool] = None
    dataConsumo: Optional[datetime] = None
    
class ProdutoSchemaUserComumAtualiza(BaseModel):
    nomeProduto: Optional[str] = None 
    validadeProduto: Optional[str] = None
    statusProduto: Optional[bool] = None
    dataConsumo: Optional[datetime] = None
    
class ProdutoSchemaISFL(BaseModel): 
    idISFL_fk: int
    nomeProduto: Optional[str] = None 
    validadeProduto: Optional[str] = None 
    statusProduto: Optional[bool] = None
    dataConsumo: Optional[datetime] = None

Base_Produto.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

#funcao de correção de inclinação
def rotacao(imagem: np.ndarray, angulo: float, background: Union[int, Tuple[int, int, int]]) -> np.ndarray:
    old_width, old_height = imagem.shape[:2]
    angulo_radian = math.radians(angulo)
    width = abs(np.sin(angulo_radian) * old_height) + abs(np.cos(angulo_radian) * old_width)
    height = abs(np.sin(angulo_radian) * old_width) + abs(np.cos(angulo_radian) * old_height)

    imagem_center = tuple(np.array(imagem.shape[1::-1]) / 2)
    rot_mat = cv2.getRotationMatrix2D(imagem_center, angulo, 1.0)
    rot_mat[1, 2] += (width - old_width) / 2
    rot_mat[0, 2] += (height - old_height) / 2
    return cv2.warpAffine(imagem, rot_mat, (int(round(height)), int(round(width))), borderValue=background)

#função de limpeza de texto
def removendo_acentos(texto):
    return ''.join(
        caractere
        for caractere in uni.normalize('NFD', texto)
        if uni.category(caractere) !='Mn'
    )
    

@rotaProdutoNovo.post("/selecao_imagem")
async def recebendoImagem(imagemApp: UploadFile) -> list:
    
    conteudo = await imagemApp.read()
    
    imagem_bytes = np.frombuffer(conteudo, np.uint8)
    
    imagemApp = cv2.imdecode(imagem_bytes, cv2.IMREAD_COLOR)
    
    if imagemApp is None:
        print("Não foi possível ler o arquivo")
    
    grayscale = cv2.cvtColor(imagemApp, cv2.COLOR_BGR2GRAY)
    angulo = determine_skew(grayscale)
    rotacionado = rotacao(imagemApp, angulo, (0, 0, 0))
    
    imagem_rotacionada = rotacionado
   
    
    imagem = cv2.cvtColor(imagem_rotacionada, cv2.COLOR_BGR2GRAY)
    
    
    res_img = modelo.predict(source=imagem, conf=0.25, iou=0.7, imgsz=640, show=False, save=False, save_txt=False, save_conf=False, save_crop=True, stream=False)

    xyxy = res_img[0].boxes.xyxy.cpu().numpy()
    
    if len(xyxy) == 0:
        print("Nenhuma região encontrada")
        return []
    
    #pega a primeira caixa detectada
    x1, y1, x2, y2 = xyxy[0]

    #converte para inteiro
    x1, y1, x2, y2 = map(int, [x1, y1, x2, y2])

    #recorta a IMAGEM ORIGINAL
    img_cortada = imagem[y1:y2, x1:x2]
    
    media = np.mean(img_cortada)
            
    #Calcula a variância global
    variancia_global = np.var(img_cortada)

    #Calcula o desvio padrão
    desvioPadrao = np.std(img_cortada)

    #lista vazia para rebecer a lista de itens encontrados na imagem
    listaItens = []
    listaOCR = []

    print(desvioPadrao, variancia_global, media)
    
    if (desvioPadrao<=38.41):
        
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(10, 10))

        imagem_clahe = clahe.apply(img_cortada)
        print("clahe aplicado e imagem chegou aqui")
      
        text = pyt.image_to_string(imagem_clahe, lang="por", config="--psm 11") #textto extraido da imagem
        padrao = r'(\d+)\s([A-ZÀ-ÿ\s]+)' #expressão regular
        resultado = re.findall(padrao, text) #o texto que tiver o padrão é salvo na lista
        palavrasChaves = ['\nGT TOTAL DE TTENS\nVALOR TOTAL ', 'IBWÁSUO ','\nCNPJ ', 'LOJASO', 'POVAGIK ', 'RIRIGUI', 'VALOR ', 'VALOR A PAGAR R',  'VALOR TOTAL R', 'VALOR À PAGAR R', 'FORNMA DE PAGAMENTO VALOR PRGO\nD','FORMA DE PAGANMENTO VALOR PRGO\nD', '\nCONSUMIDOR NW', 'FORNA DE PAGAMENTO VALOR PAGO\nD', '\nIDENTIFICADO', 'VALUR FOTAL R', 'VALOR R PAGAR RS ', '\nGT TOTAL DE T D']
        if resultado:
            for item in resultado:
                if len(item[1])>5 and not (item[1] in palavrasChaves):#verificando o segundo grupo da expressão regular para saber se o tamanho da string é menor que 5 carac. e se ela não esta contida na lista de palavras
                    listaItens.append(item[1])
                   
        listaOCR = listaItens
        
        with open("produtos_conhecidos.txt", encoding="utf-8") as arquivo:
            palavrasConhecidas = [linha.strip() for linha in arquivo if linha.strip()]

            palavrasConhecidas =[
                removendo_acentos(palavra.upper())
                for palavra in palavrasConhecidas
            ]
            
            if palavrasConhecidas:

                for it, item in enumerate(listaOCR):#percorrendo a lista de itens com indice e valor
                
                    #lista para palavras sem espaç
                    tokens = item.split()

                    for j, token in enumerate(tokens):       
                        prefixo=[]
                        
                        conectivos = ["KG", "DA", "DE", "DO", "DAS", "DOS", "ON"]
                        candidatos =[]
                        listaMesmoTamanhoLetras2 = []
                        listaMesmoTamanhoLetras3 = []
                        listaMesmoTamanhoLetras4 = []
                        listaMesmoTamanhoLetras5 = []
                        listaMesmoTamanhoLetras6 = []
                        listaMesmoTamanhoLetras7 = []
                        listaMesmoTamanhoLetras8 = []
                        listaMesmoTamanhoLetras9 = []
                        listaMesmoTamanhoLetras10 = []

                        tokens[j]= token.upper()
                        
                        if token=='UN' or token=='un' or token=='UND' or token =='DESCRIÇÃO' or token=='VLUNIT' or token=='DESCRICAO' or token=='ACRESCIMO' or token=='DESCONTO' or token=='TOTAL':
                            tokens[j] = ""
                            continue
                        
                        if len(token)<=2 and token not in conectivos:
                            tokens[j] = ""
                            continue
                        if token in palavrasConhecidas:#token na lista de palavras conhecidas
                            continue

                        elif  token not in palavrasConhecidas:#token não esta na lista de palavras conhecidas
                            for palavra in palavrasConhecidas:

                                if len(palavra) == len(token):
                                                                            
                                    match len(palavra):#tamanho da palavra da palavra presente na lista
                                        case 2:#se for 2, adicionar na lista de mesmo tamanho
                                            listaMesmoTamanhoLetras2.append(palavra)

                                        case 3:
                                            listaMesmoTamanhoLetras3.append(palavra)

                                        case 4:     
                                            listaMesmoTamanhoLetras4.append(palavra)

                                        case 5:
                                            listaMesmoTamanhoLetras5.append(palavra)

                                        case 6:
                                            listaMesmoTamanhoLetras6.append(palavra)

                                        case 7:
                                            listaMesmoTamanhoLetras7.append(palavra)

                                        case 8:
                                            listaMesmoTamanhoLetras8.append(palavra)

                                        case 9:
                                            listaMesmoTamanhoLetras9.append(palavra)

                                        case 10:
                                            listaMesmoTamanhoLetras10.append(palavra)
                                        
                                elif len(palavra) != len(token) and (palavra.startswith(token) or token.startswith(palavra)):#quando o inicio da palavra é identific
                            
                                    prefixo.append(palavra)    
                            
                                    if prefixo:
                                        prefixos_validos = []
                                        prefixos_validos = [
                                        pref for pref in prefixo
                                            if 44 < (min(len(token), len(pref)) / max(len(token), len(pref))) * 100 <= 95
                                        ]
                                        if prefixos_validos:
                                            
                                            resultadoPalavrasConhecidas = process.extractOne(
                                                token,
                                                prefixos_validos,
                                                scorer=fuzz.ratio
                                            )
                                            if resultadoPalavrasConhecidas:                          
                                                tokens[j] = resultadoPalavrasConhecidas[0]
                                                continue
                                    
                                    candidatos_proximos = [
                                        p for p in palavrasConhecidas
                                        if (abs(len(token) - len(p)) == 1 and p.startswith(token[0]))
                                    ]
                                    if candidatos_proximos:
                                        resultadoPalavrasConhecidas = process.extractOne(
                                            token,
                                            candidatos_proximos,
                                            scorer=fuzz.ratio
                                        )
                                        if resultadoPalavrasConhecidas and resultadoPalavrasConhecidas[1]>=75:    
                                            tokens[j] = resultadoPalavrasConhecidas[0] 
                                            continue
                                                                    
                                    match len(token):
                                        case 2:

                                            resultadoPalavrasConhecidas = process.extractOne(
                                                token,
                                                listaMesmoTamanhoLetras2
                                            )

                                            tokens[j] = tokens[j]  
                                            continue
                                        case 3:
                                            
                                            candidatos = [
                                                palavra for palavra in listaMesmoTamanhoLetras3
                                                if palavra.startswith(token[0])
                                            ]
                                            
                                            if candidatos:
                                                
                                                resultadoPalavrasConhecidas = process.extractOne(
                                                    token,
                                                    candidatos,
                                                    scorer=fuzz.ratio
                                                )
                                                
                                                if resultadoPalavrasConhecidas and resultadoPalavrasConhecidas[1]>=66.7:
                                                    tokens[j] = resultadoPalavrasConhecidas[0]
                                                    continue
                                            
                                            tokens[j] = ''
                                            continue
                                        case 4:     

                                            resultadoPalavrasConhecidas = process.extractOne(
                                                token,
                                                listaMesmoTamanhoLetras4,
                                                scorer=fuzz.ratio
                                            )

                                            if resultadoPalavrasConhecidas and resultadoPalavrasConhecidas[1]>=75:
                                                tokens[j] = resultadoPalavrasConhecidas[0]
                                                continue
                                        case 5:
                                            
                                            resultadoPalavrasConhecidas = process.extractOne(
                                                token,
                                                listaMesmoTamanhoLetras5,
                                                scorer=fuzz.ratio
                                            )

                                            if resultadoPalavrasConhecidas and resultadoPalavrasConhecidas[1]>=80:
                                                tokens[j] = resultadoPalavrasConhecidas[0]
                                                continue
                                        case 6:
                                            
                                            resultadoPalavrasConhecidas = process.extractOne(
                                                token,
                                                listaMesmoTamanhoLetras6,
                                                scorer=fuzz.ratio
                                            )

                                            if resultadoPalavrasConhecidas and resultadoPalavrasConhecidas[1]>=65:#83.3:#66.6
                                                tokens[j] = resultadoPalavrasConhecidas[0]
                                                continue
                                        case 7:
                                            
                                            resultadoPalavrasConhecidas = process.extractOne(
                                                token,
                                                listaMesmoTamanhoLetras7,
                                                scorer=fuzz.ratio
                                            )

                                            if resultadoPalavrasConhecidas and resultadoPalavrasConhecidas[1]>=80:
                                                tokens[j] = resultadoPalavrasConhecidas[0]
                                                continue
                                        case 8:
                                            
                                            resultadoPalavrasConhecidas = process.extractOne(
                                                token,
                                                listaMesmoTamanhoLetras8,
                                                scorer=fuzz.ratio
                                            )

                                            if resultadoPalavrasConhecidas and resultadoPalavrasConhecidas[1]>=75:
                                                tokens[j] = resultadoPalavrasConhecidas[0]
                                                continue
                                    
                                        case 9:
                                            
                                            resultadoPalavrasConhecidas = process.extractOne(
                                                token,
                                                listaMesmoTamanhoLetras9,
                                                scorer=fuzz.ratio
                                            )
                                            if resultadoPalavrasConhecidas and resultadoPalavrasConhecidas[1]>=77:
                                                tokens[j] = resultadoPalavrasConhecidas[0]
                                                continue
                                        case 10:

                                            resultadoPalavrasConhecidas = process.extractOne(
                                                token,
                                                listaMesmoTamanhoLetras10,
                                                scorer=fuzz.ratio
                                            )
                                            if resultadoPalavrasConhecidas and resultadoPalavrasConhecidas[1]>=70:
                                                tokens[j] = resultadoPalavrasConhecidas[0]
                                                continue            
                                
                    listaOCR[it] = " ".join(tokens)
                listaOCR = [item.strip() for item in listaOCR if item.strip()]
                             
        try:  
            if listaOCR is None:
                return "lista vazia"
            else:
                return listaOCR
            
        except Exception as e:
            raise HTTPException(status_code=503, detail=f"Não foi possível processar a imagem no momento, devido ao erro {e}") 
           

    elif (desvioPadrao>38.41):
        
        ret, thresh1 = cv2.threshold(img_cortada,
            0,
            255,
            cv2.THRESH_OTSU)
        
        
        text = pyt.image_to_string(thresh1, lang="por") #textto extraido da imagem
        padrao = r'(\d+)\s([A-ZÀ-ÿ\s]+)' #expressão regular
        resultado = re.findall(padrao, text) #o texto que tiver o padrão é salvo na lista
        palavrasChaves = ['\nGT TOTAL DE TTENS\nVALOR TOTAL ', 'IBWÁSUO ','\nCNPJ ', 'LOJASO', 'POVAGIK ', 'RIRIGUI', 'VALOR ', 'VALOR A PAGAR R',  'VALOR TOTAL R', 'VALOR À PAGAR R', 'FORNMA DE PAGAMENTO VALOR PRGO\nD','FORMA DE PAGANMENTO VALOR PRGO\nD', '\nCONSUMIDOR NW', 'FORNA DE PAGAMENTO VALOR PAGO\nD', '\nIDENTIFICADO', 'VALUR FOTAL R', 'VALOR R PAGAR RS ', '\nGT TOTAL DE T D']
        if resultado:
            for item in resultado:
                if len(item[1])>5 and not (item[1] in palavrasChaves):
                    listaItens.append(item[1])
                   
        listaOCR = listaItens
        with open("produtos_conhecidos.txt", encoding="utf-8") as arquivo:
            palavrasConhecidas = [linha.strip() for linha in arquivo if linha.strip()]

            palavrasConhecidas =[
                removendo_acentos(palavra.upper())
                for palavra in palavrasConhecidas
            ]
            if palavrasConhecidas:

                for it, item in enumerate(listaOCR):#percorrendo a lista de itens com indice e valor
                    
                    tokens = item.split()

                    for j, token in enumerate(tokens):#percorrendo a lista de palavras do meu item x, indice e valor (palavras do meu item x)       
                        prefixo=[]
                        #lista de palavras
                        conectivos = ["KG", "DA", "DE", "DO", "DAS", "DOS", "ON"]
                        candidatos =[]
                        listaMesmoTamanhoLetras2 = []
                        listaMesmoTamanhoLetras3 = []
                        listaMesmoTamanhoLetras4 = []
                        listaMesmoTamanhoLetras5 = []
                        listaMesmoTamanhoLetras6 = []
                        listaMesmoTamanhoLetras7 = []
                        listaMesmoTamanhoLetras8 = []
                        listaMesmoTamanhoLetras9 = []
                        listaMesmoTamanhoLetras10 = []

                        tokens[j]= token.upper()
                        
                        if token=='UN' or token=='un' or token=='UND' or token =='DESCRIÇÃO' or token=='VLUNIT' or token=='DESCRICAO' or token=='ACRESCIMO' or token=='DESCONTO' or token=='TOTAL':
                            tokens[j] = ""
                            continue
                        
                        if len(token)<=2 and token not in conectivos:
                            tokens[j] = ""
                            continue
                        if token in palavrasConhecidas:#token na lista de palavras conhecidas
                            continue

                        elif  token not in palavrasConhecidas:#token não esta na lista de palavras conhecidas
                            for palavra in palavrasConhecidas:

                                if len(palavra) == len(token):
                                                                            
                                    match len(palavra):#tamanho da palavra da palavra presente na lista
                                        case 2:#se for 2, adicionar na lista de mesmo tamanho
                                            listaMesmoTamanhoLetras2.append(palavra)

                                        case 3:
                                            listaMesmoTamanhoLetras3.append(palavra)

                                        case 4:     
                                            listaMesmoTamanhoLetras4.append(palavra)

                                        case 5:
                                            listaMesmoTamanhoLetras5.append(palavra)

                                        case 6:
                                            listaMesmoTamanhoLetras6.append(palavra)

                                        case 7:
                                            listaMesmoTamanhoLetras7.append(palavra)

                                        case 8:
                                            listaMesmoTamanhoLetras8.append(palavra)

                                        case 9:
                                            listaMesmoTamanhoLetras9.append(palavra)

                                        case 10:
                                            listaMesmoTamanhoLetras10.append(palavra)
                                        
                                elif len(palavra) != len(token) and (palavra.startswith(token) or token.startswith(palavra)):#quando o inicio da palavra é identific
                            
                                    prefixo.append(palavra)    
                            
                                    if prefixo:
                                        prefixos_validos = []
                                        prefixos_validos = [
                                        pref for pref in prefixo
                                            if 44 < (min(len(token), len(pref)) / max(len(token), len(pref))) * 100 <= 95
                                        ]
                                        if prefixos_validos:
                                            
                                            resultadoPalavrasConhecidas = process.extractOne(
                                                token,
                                                prefixos_validos,
                                                scorer=fuzz.ratio
                                            )
                                            if resultadoPalavrasConhecidas:                          
                                                tokens[j] = resultadoPalavrasConhecidas[0]
                                                continue
                                    
                                    candidatos_proximos = [
                                        p for p in palavrasConhecidas
                                        if (abs(len(token) - len(p)) == 1 and p.startswith(token[0]))
                                    ]
                                    if candidatos_proximos:#and palavra.startswith(token[0]))
                                        resultadoPalavrasConhecidas = process.extractOne(
                                            token,
                                            candidatos_proximos,
                                            scorer=fuzz.ratio
                                        )
                                        if resultadoPalavrasConhecidas and resultadoPalavrasConhecidas[1]>=75:    
                                            tokens[j] = resultadoPalavrasConhecidas[0] 
                                            continue
                                                                    
                                    match len(token):
                                        case 2:#se o meu token ter tamanho 2, faço a comparação entre ele e a minha lista respectiva

                                            resultadoPalavrasConhecidas = process.extractOne(
                                                token,
                                                listaMesmoTamanhoLetras2
                                            )

                                            tokens[j] = tokens[j]  
                                            continue
                                        case 3:
                                            
                                            candidatos = [
                                                palavra for palavra in listaMesmoTamanhoLetras3
                                                if palavra.startswith(token[0])
                                            ]
                                            
                                            if candidatos:
                                                
                                                resultadoPalavrasConhecidas = process.extractOne(
                                                    token,
                                                    candidatos,
                                                    scorer=fuzz.ratio
                                                )
                                                # print(resultadoPalavrasConhecidas)
                                                if resultadoPalavrasConhecidas and resultadoPalavrasConhecidas[1]>=66.7:
                                                    tokens[j] = resultadoPalavrasConhecidas[0]
                                                    continue
                                            
                                            tokens[j] = ''
                                            continue
                                        case 4:     

                                            resultadoPalavrasConhecidas = process.extractOne(
                                                token,
                                                listaMesmoTamanhoLetras4,
                                                scorer=fuzz.ratio
                                            )

                                            if resultadoPalavrasConhecidas and resultadoPalavrasConhecidas[1]>=75:
                                                tokens[j] = resultadoPalavrasConhecidas[0]
                                                continue
                                        case 5:
                                            
                                            resultadoPalavrasConhecidas = process.extractOne(
                                                token,
                                                listaMesmoTamanhoLetras5,
                                                scorer=fuzz.ratio
                                            )

                                            if resultadoPalavrasConhecidas and resultadoPalavrasConhecidas[1]>=80:
                                                tokens[j] = resultadoPalavrasConhecidas[0]
                                                continue
                                        case 6:
                                            
                                            resultadoPalavrasConhecidas = process.extractOne(
                                                token,
                                                listaMesmoTamanhoLetras6,
                                                scorer=fuzz.ratio
                                            )

                                            if resultadoPalavrasConhecidas and resultadoPalavrasConhecidas[1]>=65:#83.3:#66.6
                                                tokens[j] = resultadoPalavrasConhecidas[0]
                                                continue
                                        case 7:
                                            
                                            resultadoPalavrasConhecidas = process.extractOne(
                                                token,
                                                listaMesmoTamanhoLetras7,
                                                scorer=fuzz.ratio
                                            )

                                            if resultadoPalavrasConhecidas and resultadoPalavrasConhecidas[1]>=80:
                                                tokens[j] = resultadoPalavrasConhecidas[0]
                                                continue
                                        case 8:
                                            
                                            resultadoPalavrasConhecidas = process.extractOne(
                                                token,
                                                listaMesmoTamanhoLetras8,
                                                scorer=fuzz.ratio
                                            )

                                            if resultadoPalavrasConhecidas and resultadoPalavrasConhecidas[1]>=75:
                                                tokens[j] = resultadoPalavrasConhecidas[0]
                                                continue
                                    
                                        case 9:
                                            
                                            resultadoPalavrasConhecidas = process.extractOne(
                                                token,
                                                listaMesmoTamanhoLetras9,
                                                scorer=fuzz.ratio
                                            )
                                            if resultadoPalavrasConhecidas and resultadoPalavrasConhecidas[1]>=77:
                                                tokens[j] = resultadoPalavrasConhecidas[0]
                                                continue
                                        case 10:

                                            resultadoPalavrasConhecidas = process.extractOne(
                                                token,
                                                listaMesmoTamanhoLetras10,
                                                scorer=fuzz.ratio
                                            )
                                            if resultadoPalavrasConhecidas and resultadoPalavrasConhecidas[1]>=70:
                                                tokens[j] = resultadoPalavrasConhecidas[0]
                                                continue            
                                
                    listaOCR[it] = " ".join(tokens)
                listaOCR = [item.strip() for item in listaOCR if item.strip()]
        try: 
            if listaOCR is None:
                raise HTTPException(status_code=503, detail="Lista vazia")
            else:
                return listaOCR
        except Exception as e:
            raise HTTPException(status_code=503, detail=f"Não foi possível processar a imagem no momento, devido ao erro {e}") 
           

@rotaProdutoNovo.post("/produtos_identificados")
async def tranformandoListaProdutos_Json(imagem: UploadFile):
    resultado = []
    l = await recebendoImagem(imagem)
   
    for item in l:
        itensJson = {"idProduto": None, "idUsuario_fk": None,"idISFL_fk": None, "nomeProduto": item, "dataValidade": None,  "statusProduto": None, "dataConsumo": None}
    
        resultado.append(itensJson)
    
    return resultado


#metodo de criar produtos - lista de itens
@rotaProdutoNovo.post("/criar_produto")
async def criar_produto(imagem: UploadFile,  idUsuario_fk: int = Form(...), db: Session = Depends(get_db)):#"idProduto": None, "idUsuarioFK": None,"idISFL_fk": None, "nomeProduto": item, "dataValidade": None
    
    produtos = await tranformandoListaProdutos_Json(imagem)
   
    
    if produtos:
        for produto in produtos:
            novo_produto = Produto(
                
                idUsuario_fk = idUsuario_fk, 
                idISFL_fk = produto["idISFL_fk"],
                nomeProduto = produto["nomeProduto"],
                validadeProduto = produto["dataValidade"],
                statusProduto = produto["statusProduto"],
                dataConsumo = produto["dataConsumo"]

            )
        
            db.add(novo_produto)
        db.commit()
        return True
    else:
        print("lista de produtos vazia")
        return False
    
    
@rotaProdutoNovo.post("/criar_produtoISFL")
async def criar_produtoISFL(imagem: UploadFile,  idISFL_fk: int = Form(...), db: Session = Depends(get_db)):#"idProduto": None, "idUsuarioFK": None,"idISFL_fk": None, "nomeProduto": item, "dataValidade": None
    
    produtos = await tranformandoListaProdutos_Json(imagem)
   
    if produtos:
        for produto in produtos:
            novo_produto = Produto(
                idUsuario_fk = produto["idUsuario_fk"], 
                idISFL_fk = idISFL_fk,
                nomeProduto= produto["nomeProduto"],
                validadeProduto= produto["dataValidade"],
                statusProduto =produto["statusProduto"],
                dataConsumo = produto["dataConsumo"]
            )
        
            db.add(novo_produto)
        db.commit()
        return True
    else:
        print("lista de produtos vazia")
        return False
    
@rotaProdutoNovo.post("/visualizandoProdutos")
def lendoItens(produto: ProdutoSchemaUserComum, db: Session = Depends(get_db)):

    try: 
        consulta = db.query(Produto)
        resultado = consulta.filter(Produto.idUsuario_fk == produto.idUsuario_fk).all()
        
        if resultado:
            return [
                {
                    "idProduto": p.idProduto,
                    "nomeProduto": p.nomeProduto,
                    "validadeProduto": p.validadeProduto,
                    "statusProduto": p.statusProduto,
                    "dataConsumo": p.dataConsumo
                }
                for p in resultado
            ]
        else:
            return []
            
    except HTTPException:
        print('Erro ao realizar a busca de itens')
        
@rotaProdutoNovo.post("/visualizandoProdutosISFL")
def lendoItensISFL(produto: ProdutoSchemaISFL, db: Session = Depends(get_db)):

    try: 
        consulta = db.query(Produto)
        resultado = consulta.filter(Produto.idISFL_fk == produto.idISFL_fk).all()
        
        if resultado:
            return [
                {
                    "idProduto": p.idProduto,
                    "nomeProduto": p.nomeProduto,
                    "validadeProduto": p.validadeProduto,
                    "statusProduto": p.statusProduto,
                    "dataConsumo": p.dataConsumo
                    
                }
                for p in resultado
            ]
           
        else:
            return []
            
    except HTTPException:
        print('Erro ao realizar a busca de itens')

@rotaProdutoNovo.put("/atualizando_produtos/{idproduto}")
def atualizando_produtos(idproduto:  int, dados_novos: ProdutoSchemaUserComumAtualiza, db: Session = Depends(get_db)):

    try: 
        consulta = db.query(Produto)
        produto = consulta.filter(Produto.idProduto == idproduto).first()
        
        if produto:
            produto.nomeProduto = dados_novos.nomeProduto
            produto.validadeProduto= dados_novos.validadeProduto
            produto.statusProduto = dados_novos.statusProduto
            produto.dataConsumo = dados_novos.dataConsumo
                
        db.commit() 
        return {"mensagem": "Produto atualizado"}  
                 
    except HTTPException as e:
        print(f'Erro ao tentar excluir o produto: {e}')


@rotaProdutoNovo.delete("/excluindoProdutos/{idproduto}")
def excluindo_produtos(idproduto:  int, db: Session = Depends(get_db)):

    try: 
        consulta = db.query(Produto)
        produto = consulta.filter(Produto.idProduto == idproduto).first()
        
        if produto:
            
            db.delete(produto)    
            db.commit()  
            return {"mensgaem": "Produto excluído"}     
        else:
            raise HTTPException(
                status_code=404,
                detail="Produto não encontrado"
            )
    except Exception as e:
        print(f'Erro ao tentar excluir o produto: {e}')
        

# #**********METODOS PARA PRODUTOS FRACIONADOS**********

# #metodo de adicionar produto fracionado
# #função que recebe a imagem de um item fracionado e faz a extração de texto
# @rotaProdutoNovo.post("/selecao_imagemFracionado")
# async def recebendoImagemFracionado(imagem: UploadFile): #img: UploadFile/imagemRecebida
   
#     listaItens = []
#     listaOCR = []
#     lista_final = []
#     bytes_imagem = await imagem.read()
       
#     imagem_array = np.frombuffer(bytes_imagem, dtype=np.uint8)
    
#     imagem = cv2.imdecode(imagem_array, cv2.IMREAD_GRAYSCALE)
    
#     text = pyt.image_to_string(imagem, lang="por")

#     padraoItem = r'([A-ZÀ-ÿ0-9\s]+)'
#     nome = re.findall(padraoItem, text)
    
#     padraoValidade = r'VALIDADE[: ]*(\d{2}[/-]\d{2}[/-]\d{2})'
#     validade = re.findall(padraoValidade, text)
    
    
#     linhas = text.splitlines()

#     for linha in linhas:
#         linha = linha.strip()
#         if linha:
#             nome = linha
#             break
        
#     if nome and validade:
#             nomeProduto = nome
#             dataValidade = validade
                    
#             listaItens.append((nomeProduto, dataValidade))

#     else:
#         print("Não foi possível identificar o item e sua validade")
            
    
#     listaOCR = listaItens

#     try: 
#         response = client.models.generate_content(
#             model="gemini-2.5-flash",
#             contents=f"Quero que vc retorne essa lista {listaOCR} em outra lista, mas que o primeiro item da lista esteja escrito de maneira correta. Formato de saida: ['item 1', 'item 2', ...]. Sem frase introdutoria",
#         )
  
#         texto_limpo = response.text.replace("```python", "").replace("```json", "").replace("Aqui está a lista corrigida:", "").replace("```", "")
       
#         lista_final = ast.literal_eval(texto_limpo)
        
#         if lista_final is None:
#             raise HTTPException(status_code=503, detail="Serviço de IA indisponível, tente novamente")
#         else:
#             print(lista_final)
#             return lista_final
        
        
#     except (ServerError, Exception) as e:
#         print(f"Erro ao chamar Gemini: {e}")
#         raise HTTPException(status_code=503, detail="Não foi possível processar a imagem no momento") 
           
# #metodo de recebimento, tratamento e extração de texto em imagem
# @rotaProdutoNovo.post("/produto_identificadoFracionado")
# async def tranformandoProdutoFracionado_Json(imagem: UploadFile):
    

#     resultado = []
#     l = await recebendoImagemFracionado(imagem)
   
    
#     for item, dataValidade in l:
#         itensJson = {"idProduto": None, "idUsuario_fk": None,"idISFL_fk": None, "nomeProduto": item, "dataValidade": dataValidade}
    
#         resultado.append(itensJson)
    
#     return resultado


# #metodo de criar produtos - lista de itens
# @rotaProdutoNovo.post("/criar_produtoFracionado")
# async def criar_produto(imagem: UploadFile,  idUsuario_fk: int = Form(...), db: Session = Depends(get_db)):#"idProduto": None, "idUsuarioFK": None,"idISFL_fk": None, "nomeProduto": item, "dataValidade": None
    
#     produtos = await tranformandoProdutoFracionado_Json(imagem)
   
#     for produto in produtos:
#         novo_produto = Produto(
            
#             idUsuario_fk = idUsuario_fk,
#             idISFL_fk = produto["idISFL_fk"],
#             nomeProduto= produto["nomeProduto"],
#             validadeProduto= produto["dataValidade"],

#         )
    
#         db.add(novo_produto)
#     db.commit()
    

#     return {"mensagem": "Produto salvo"}


# #metodo de visualizacao de itens que foi salvo no banco -> para o app
# #metodo de login - leitura de dados no banco- user comum
# @rotaProdutoNovo.post("/visualizandoProdutoFracionado")
# def lendoItemFracionado(produto: ProdutoSchemaUserComum, db: Session = Depends(get_db)):

#     try: 
#         consulta = db.query(Produto)
#         resultado = consulta.filter(Produto.idUsuario_fk == produto.idUsuario_fk).all()
        
#         if resultado:
#             return [
#                 {
#                     "idProduto": p.idProduto,
#                     "nomeProduto": p.nomeProduto,
#                     "validadeProduto": p.validadeProduto
#                 }
#                 for p in resultado
#             ]
#         else:
#             return []
            
#     except HTTPException:
#         print('Erro ao realizar a busca de itens')
        

# #metodo de editar
# #o metodo ira receber o id do produto selecionado e por meio do id selecionado 
# # a alteração do nome e a inclusão da validade no banco será alterada
# @rotaProdutoNovo.put("/atualizando_produtoFracionado/{idproduto}")
# def atualizando_produtoFracionado(idproduto:  int, dados_novos: ProdutoSchemaUserComum, db: Session = Depends(get_db)):

#     try: 
#         consulta = db.query(Produto)
#         produto = consulta.filter(Produto.idProduto == idproduto).first()
        
#         if produto:
#                 produto.nomeProduto = dados_novos.nomeProduto
#                 produto.validadeProduto= dados_novos.validadeProduto
                
#         db.commit() 
#         return {"mensagem": "Produto atualizado"}  
                 
#     except HTTPException as e:
#         print(f'Erro ao tentar excluir o produto: {e}')


# #metodo de delete
# @rotaProdutoNovo.delete("/excluindoProdutoFracionado/{idProduto}")
# def excluindo_produtoFracionado(idproduto:  int, db: Session = Depends(get_db)):

#     try: 
#         consulta = db.query(Produto)
#         produto = consulta.filter(Produto.idProduto == idproduto).first()
        
#         if produto:
            
#             db.delete(produto)    
#             db.commit()  
#             return {"mensgaem": "Produto excluído"}     
#         else:
#             raise HTTPException(
#                 status_code=404,
#                 detail="Produto não encontrado"
#             )
#     except Exception as e:
#         print(f'Erro ao tentar excluir o produto: {e}')

  