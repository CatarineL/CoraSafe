from typing import Optional
from PIL import Image
from fastapi import Depends, FastAPI, Form, HTTPException, UploadFile
import numpy as np
import cv2
from pydantic import BaseModel
import pytesseract as pyt
import re
from sqlalchemy import Integer, create_engine, Column, String
from sqlalchemy.orm import Session, declarative_base, sessionmaker
from matplotlib import pyplot as plt
from sqlalchemy import null
from google import genai
from google.genai.errors import ServerError
from ultralytics import YOLO
from fastapi import APIRouter, Depends, HTTPException
from rapidfuzz import process,fuzz
from spellchecker import SpellChecker
import unicodedata as uni
import math
from typing import Tuple, Union
import cv2
import numpy as np
from deskew import determine_skew

#configuração da rota
rotaMedicamentoNovo = APIRouter()

modelo = YOLO('C:/Users/catar/runs/detect/train-5/weights/best.pt')


DATABASE_URL = ""

#conexão
engine = create_engine(DATABASE_URL)

#sessão
SessionLocal = sessionmaker(bind=engine)

#base de medicamento
Base_Medicamento = declarative_base()

class Medicamento(Base_Medicamento):
    __tablename__ = "medicamento"

    idMedicamento = Column("idmedicamento", Integer, primary_key=True)
    idUsuario_fk = Column("idusuario_fk", Integer)
    idISFL_fk = Column("idisfl_fk", Integer)
    nomeMedicamento = Column("nomemedicamento", String)
    validadeMedicamento = Column("validademedicamento", String)
    para = Column("para", String)
    horarioMedicamentoIntervalo = Column("horariomedicamentointervalo", Integer)
    

#schema (tabela) de medicamento 
class MedicamentoSchema(BaseModel): 
    idUsuario_fk: None
    idISFL_fk: None
    nomeMedicamento: str 
    validadeMedicamento: None 
    para: Optional[str] = None
    horarioMedicamentoIntervalo: Optional[str] = None
    

class MedicamentoSchemaUserComum(BaseModel):
    idUsuario_fk: int
    nomeMedicamento: Optional[str] = None 
    validadeMedicamento: Optional[str] = None
    para: Optional[str] = None
    horarioMedicamentoIntervalo: Optional[str] = None 
    
class MedicamentoSchemaISFL(BaseModel):
    idISFL_fk: int
    nomeMedicamento: Optional[str] = None 
    validadeMedicamento: Optional[str] = None
    para: Optional[str] = None
    horarioMedicamentoIntervalo: Optional[str] = None 
    
class MedicamentoSchemaUserComumAtualiza(BaseModel):
    nomeMedicamento: Optional[str] = None 
    validadeMedicamento: Optional[str] = None
    horarioMedicamentoIntervalo: Optional[str] = None

class MedicamentoSchemaISFLAtualiza(BaseModel):
    nomeMedicamento: Optional[str] = None 
    validadeMedicamento: Optional[str] = None
    para: Optional[str] = None
    horarioMedicamentoIntervalo: Optional[str] = None
    
Base_Medicamento.metadata.create_all(bind=engine)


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
    
#função de extração de texto em imagem
@rotaMedicamentoNovo.post("/selecao_imagem")
async def recebendoImagem(imagemApp: UploadFile) -> list: #img: UploadFile/imagemRecebida
   #converte o buffer do OpenCV em bytes puros do Python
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

    #recorta a imagem original
    img_cortada = imagem[y1:y2, x1:x2]

    #Calcula o desvio padrão
    desvioPadrao = np.std(img_cortada)

    #lista vazia para rebecer a lista de itens encontrados na imagem
    listaItens = []
    listaOCR = []
    
    #imagem de baixo até medio contraste
    if (desvioPadrao<=38.41): #imagem de baixo a medio contraste
        
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(10, 10))

        # # 3. Aplicar o CLAHE na imagem de entrada
        imagem_clahe = clahe.apply(img_cortada)
        print("clahe aplicado e imagem chegou aqui")
        
        text = pyt.image_to_string(imagem_clahe, lang="por") #textto extraido da imagem
        padrao = r'(\d+)\s([A-ZÀ-ÿ\s]+)' #expressão regular
        resultado = re.findall(padrao, text) #o texto que tiver o padrão é salvo na lista
        palavrasChaves = ['\nGT TOTAL DE TTENS\nVALOR TOTAL ', 'IBWÁSUO ','\nCNPJ ', 'LOJASO', 'POVAGIK ', 'RIRIGUI', 'VALOR ', 'VALOR A PAGAR R',  'VALOR TOTAL R', 'VALOR À PAGAR R', 'FORNMA DE PAGAMENTO VALOR PRGO\nD','FORMA DE PAGANMENTO VALOR PRGO\nD', '\nCONSUMIDOR NW', 'FORNA DE PAGAMENTO VALOR PAGO\nD', '\nIDENTIFICADO', 'VALUR FOTAL R', 'VALOR R PAGAR RS ', '\nGT TOTAL DE T D']
        if resultado:
            for item in resultado:
                if len(item[1])>5 and not (item[1] in palavrasChaves):#verificando o segundo grupo da expressão regular para saber se o tamanho da string é menor que 5 carac. e se ela não esta contida na lista de palavras
                    listaItens.append(item[1])
                    
        listaOCR = listaItens
        
        with open("remedios_conhecidos.txt", encoding="utf-8") as arquivo:
            palavrasConhecidas = [linha.strip() for linha in arquivo if linha.strip()]

            palavrasConhecidas =[
                removendo_acentos(palavra.upper())
                for palavra in palavrasConhecidas
            ]
            
            if palavrasConhecidas:

                for it, item in enumerate(listaOCR):#percorrendo a lista de itens com indice e valor
                
                    #lista para palavras sem espaç
                    tokens = item.split()

                    for j, token in enumerate(tokens):#percorrendo a lista de palavras do meu item x, indice e valor (palavras do meu item x)       
                        prefixo=[]
                        #lista de palavras
                        conectivos_vitaminas = ["DA", "DE", "DO", "XR", "A", "B", "C", "D", "E"]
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
                        
                        if len(token)<=2 and token not in conectivos_vitaminas:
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
                raise HTTPException(status_code=503, detail="Lista Vazia")
            else:
                return listaOCR
            
        except Exception as e:
            raise HTTPException(status_code=503, detail=f"Não foi possível processar a imagem no momento, devido ao erro {e}") 

    elif (desvioPadrao>38.41):
                
        
        ret, thresh1 = cv2.threshold (img_cortada, 135, 255, cv2.THRESH_BINARY)
        
        text = pyt.image_to_string(thresh1, lang="por") #textto extraido da imagem
        padrao = r'(\d+)\s([A-ZÀ-ÿ\s]+)' #expressão regular
        resultado = re.findall(padrao, text) #o texto que tiver o padrão é salvo na lista
        palavrasChaves = ['\nGT TOTAL DE TTENS\nVALOR TOTAL ', 'IBWÁSUO ','\nCNPJ ', 'LOJASO', 'POVAGIK ', 'RIRIGUI', 'VALOR ', 'VALOR A PAGAR R',  'VALOR TOTAL R', 'VALOR À PAGAR R', 'FORNMA DE PAGAMENTO VALOR PRGO\nD','FORMA DE PAGANMENTO VALOR PRGO\nD', '\nCONSUMIDOR NW', 'FORNA DE PAGAMENTO VALOR PAGO\nD', '\nIDENTIFICADO', 'VALUR FOTAL R', 'VALOR R PAGAR RS ', '\nGT TOTAL DE T D']
        if resultado:
            for item in resultado:
                if len(item[1])>5 and not (item[1] in palavrasChaves):
                    listaItens.append(item[1])
                    
        listaOCR = listaItens
        with open("remedios_conhecidos.txt", encoding="utf-8") as arquivo:
            palavrasConhecidas = [linha.strip() for linha in arquivo if linha.strip()]

            palavrasConhecidas =[
                removendo_acentos(palavra.upper())
                for palavra in palavrasConhecidas
            ]
            
            if palavrasConhecidas:

                for it, item in enumerate(listaOCR):#percorrendo a lista de itens com indice e valor
                
                    #lista para palavras sem espac
                    tokens = item.split()

                    for j, token in enumerate(tokens):#percorrendo a lista de palavras do meu item x, indice e valor (palavras do meu item x)       
                        prefixo=[]
                        #lista de palavras
                        conectivos_vitaminas = ["DA", "DE", "DO", "XR", "A", "B", "C", "D", "E"]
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
                        
                        if len(token)<=2 and token not in conectivos_vitaminas:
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
                raise HTTPException(status_code=503, detail="Lista vazia")
            else:
                return listaOCR
            
        except Exception as e:
            raise HTTPException(status_code=503, detail=f"Não foi possível processar a imagem no momento, devido ao erro {e}") 
                      
   

@rotaMedicamentoNovo.post("/medicamentos_identificados")
#função de transformação de lista em json
async def tranformandoListaMedicamentos_Json(imagem: UploadFile):
    
    resultado = []
    l = await recebendoImagem(imagem)

    for item in l:
        itensJson = {"idMedicamento": None, "idUsuario_fk": None,"idISFL_fk": None, "nomeMedicamento": item, "validadeMedicamento": None, "para": None, "horarioMedicamentoIntervalo": None}
    
        resultado.append(itensJson)
    
    return resultado


#metodo de criar produtos
@rotaMedicamentoNovo.post("/criar_medicamento")
async def criar_medicamento(imagem: UploadFile,  idUsuario_fk: int = Form(...), db: Session = Depends(get_db)):#"idProduto": None, "idUsuarioFK": None,"idISFL_fk": None, "nomeProduto": item, "dataValidade": None
    
    medicamentos = await tranformandoListaMedicamentos_Json(imagem)
    if medicamentos:
        for medicamento in medicamentos:
            novo_medicamento = Medicamento(
                idUsuario_fk = idUsuario_fk, 
                idISFL_fk = medicamento["idISFL_fk"],
                nomeMedicamento = medicamento["nomeMedicamento"],
                validadeMedicamento = medicamento["validadeMedicamento"],
                para = medicamento["para"],
                horarioMedicamentoIntervalo = medicamento["horarioMedicamentoIntervalo"]
            )
        
            db.add(novo_medicamento)
            print("Medicamento adicionado:", novo_medicamento.nomeMedicamento)
        db.commit()
        return True
    else: 
        print("lista de medicamentos vazia")
        return False



@rotaMedicamentoNovo.post("/criar_medicamentoISFL")
async def criar_medicamentoISFL(imagem: UploadFile,  idISFL_fk: int = Form(...), db: Session = Depends(get_db)):#"idProduto": None, "idUsuarioFK": None,"idISFL_fk": None, "nomeProduto": item, "dataValidade": None
    
    medicamentos = await tranformandoListaMedicamentos_Json(imagem)
   
    if medicamentos:
        for medicamento in medicamentos:
            novo_produto = Medicamento(
                
                idUsuario_fk = medicamento["idUsuario_fk"],
                idISFL_fk = idISFL_fk,
                nomeMedicamento = medicamento["nomeMedicamento"],
                validadeMedicamento = medicamento["validadeMedicamento"],
                para = medicamento["para"],
                horarioMedicamentoIntervalo = medicamento["horarioMedicamentoIntervalo"]

            )
        
            db.add(novo_produto)
        db.commit()
        return True
    else:
        print("lista de medicamentos vazia")
        return False
    
@rotaMedicamentoNovo.post("/visualizandoMedicamentos")
def lendoItens(medicamento: MedicamentoSchemaUserComum, db: Session = Depends(get_db)):

    try: 
        #consultando a tabela de Usuario no banco
        consulta = db.query(Medicamento)
        resultado = consulta.filter(Medicamento.idUsuario_fk == medicamento.idUsuario_fk).all()
        
        if resultado:
            return [
                {
                    "idMedicamento": m.idMedicamento,
                    "nomeMedicamento": m.nomeMedicamento,
                    "validadeMedicamento": m.validadeMedicamento,
                    "para": m.para,
                    "horarioMedicamentoIntervalo": m.horarioMedicamentoIntervalo
                }
                for m in resultado
            ]
        else:
            return []
            
    except HTTPException:
        print('Erro ao realizar a busca de itens')
        
@rotaMedicamentoNovo.post("/visualizandoMedicamentosISFL")
def lendoItensISFL(medicamento: MedicamentoSchemaISFL, db: Session = Depends(get_db)):

    try: 
        #consultando a tabela de Usuario no banco
        consulta = db.query(Medicamento)
        resultado = consulta.filter(Medicamento.idISFL_fk == medicamento.idISFL_fk).all()
        
        if resultado:
            return [
                {
                    "idMedicamento": m.idMedicamento,
                    "nomeMedicamento": m.nomeMedicamento,
                    "validadeMedicamento": m.validadeMedicamento,
                    "para": m.para,
                    "horarioMedicamentoIntervalo": m.horarioMedicamentoIntervalo
                }
                for m in resultado
            ]
        else:
            return []
            
    except HTTPException:
        print('Erro ao realizar a busca de itens')
               
@rotaMedicamentoNovo.put("/atualizando_medicamentos/{idmedicamento}")
def atualizando_medicamentos(idmedicamento:  int, dados_novos: MedicamentoSchemaUserComumAtualiza, db: Session = Depends(get_db)):

    try:
        consulta = db.query(Medicamento)
        medicamento = consulta.filter(Medicamento.idMedicamento == idmedicamento).first()
        
        if medicamento:
            medicamento.nomeMedicamento = dados_novos.nomeMedicamento
            medicamento.validadeMedicamento = dados_novos.validadeMedicamento
            medicamento.horarioMedicamentoIntervalo = dados_novos.horarioMedicamentoIntervalo
                
                
        db.commit() 
        return {"mensagem": "Medicamento atualizado"}  
                 
    except HTTPException as e:
        print(f'Erro ao tentar excluir o medicamaneto: {e}')
        
@rotaMedicamentoNovo.put("/atualizando_medicamentosISFL/{idmedicamento}")
def atualizando_medicamentos(idmedicamento:  int, dados_novos: MedicamentoSchemaISFLAtualiza, db: Session = Depends(get_db)):

    try: 
        consulta = db.query(Medicamento)
        medicamento = consulta.filter(Medicamento.idMedicamento == idmedicamento).first()
        
        if medicamento:
            medicamento.nomeMedicamento = dados_novos.nomeMedicamento
            medicamento.validadeMedicamento = dados_novos.validadeMedicamento
            medicamento.para =  dados_novos.para
            medicamento.horarioMedicamentoIntervalo = dados_novos.horarioMedicamentoIntervalo
                
        db.commit() 
        return {"mensagem": "Medicamento atualizado"}  
                 
    except HTTPException as e:
        print(f'Erro ao tentar excluir o medicamaneto: {e}')

#metodo de delete - lista de itens
@rotaMedicamentoNovo.delete("/excluindoMedicamentos/{idmedicamento}")
def excluindo_produtos(idmedicamento:  int, db: Session = Depends(get_db)):

    try: 
        consulta = db.query(Medicamento)
        medicamento = consulta.filter(Medicamento.idMedicamento == idmedicamento).first()
        
        if medicamento:
            
            db.delete(medicamento)    
            db.commit()  
            return {"mensgaem": "Medicamento excluído"}     
        else:
            raise HTTPException(
                status_code=404,
                detail="Medicamento não encontrado"
            )
    except Exception as e:
        print(f'Erro ao tentar excluir o medicamento: {e}')