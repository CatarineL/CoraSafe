# CoraSafe

## 1. Introdução e Objetivos
A aplicação possui como público-alvo a população idosa. No
contexto dessa população, o objetivo do projeto é fazer a
inclusão digital de idosos que residem sozinhos ou com seus
familiares, e instituições de longa permanência, de modo a
ter potencial para haver redução de resíduos sólidos, em
especial o de alimentos perecíveis pelo controle de data de
validade.
O projeto possui como objetivo secundário fazer o
gerenciamento de medicamentos, pois uma vez
armazenados os diferentes usuários da aplicação poderão
saber em que horário eles deverão ser consumidos, isso
dentro do âmbito familiar (idoso/responsável) e institucional
(idosos/cuidadores/outros profissionais).

- O app inclui três tipos de pessoas, sendo para a pessoa idosa, seu responsável
(familiar/cuidador) e para o representante de um lar de longa permanência;
Por meio da visão computacional e OCR (Reconhecimento Óptico de Caracteres) estudar
como fazer o agrupamento de alimentos lidos em uma nota fiscal (compra de
supermercado) gerando assim uma dispensa virtual;
- Notificações a respeito de alimentos prestes a vencer e de medicamentos a serem ingeridos
serão enviadas à ele e a seu responsável;
- E potencial para auxiliar usuários a redução de desperdício de alimentos e contribuir para uma rotina mais saudável para as
pessoas.

## 2. Tecnologias utilizadas
- Python
- Dart (Flutter)
- PostgreSQL
- Yolo 11 (nano)
- Tesseract
- Kaggle
- Roboflow
- FastAPI

## 3. Funcionalidades
Os objetivos específicos do projeto foram baseados nas funcionalidades propostas para a aplicação. 
A seguir temos os Objetivos Esperados:
Objetivos Esperados
Conforme especificado anteriormente, o projeto abrangerá pessoas idosas, responsáveis e instituições, nesse sentido, o projeto atribuirá para cada um desses tipos de usuários da aplicação diferentes funcionalidades. A seguir analisaremos as funcionalidades para cada um desses usuários:

Pessoa Idosa (60+):
-	Adição de produtos;
-	Adição de Medicamentos;
-	Prato do Dia;
-	Painel de Monitoramento

Responsável/Familiar:
-	Produtos com validade próxima
-   Horário de ingestão de Medicamentos
-	Painel de Monitoramento

Instituição de Longa Permanência (Asilos):
-	Adicionar Produtos
-	Adicionar Medicamentos
-	Prato do Dia
-	Doação
-	Painel de Monitoramento

Analisados os tipos de funcionalidades atribuídas a cada um desses usuários, a seguir analisaremos de maneira mais detalhada o que cada funcionalidade representa dentro do sistema no contexto de cada usuário tendo como referência os itens do Menu Principal de cada usuário:

Requisitos Funcionais do projeto

- Pessoa Idosa/60+:
- Itens do Menu principal

    -	Adição de produtos
    -	Essa funcionalidade permite que o usuário consiga adicionar produtos em uma despensa virtual totalmente dinâmica, as sub-funcionalidades dentro dessa seção são:

    -	A adição de produtos é feita por meio de leitura de nota fiscal
        -	Ler Lista
        -	Permitir que o usuário consiga visualizar os produtos adicionados e caso ele achar necessário fazer a edição do nome e validade do elemento ou exclusão dele
    -	Visualizar despensa atual
        o	Permitir que o usuário consiga visualizar os produtos com validade próxima
    -	Visualizar os produtos com validade próxima
        o	Permitir que o usuário consiga visualizar o Painel de Monitoramento
    -	Ver, baixar e compartilhar relatório
        o	Permitir que o usuário e seu responsável recebam alertas de produtos prestes a vencer de produtos de sua despensa virtual
    -	Adicionar medicamentos
        -	Essa funcionalidade permite que o usuário consiga adicionar medicamentos em uma despensa virtual totalmente dinâmica, as sub-funcionalidades dentro dessa seção são:
        -	A adição de medicamentos, assim como os produtos será feita por meio de da lista de medicamentos comprados, com o (OCR)
        -	Ler lista
        -	Permitir que o usuário consiga visualizar os medicamentos adicionados e caso ele achar necessário fazer a edição do nome e horário de consumo do elemento ou exclusão dele
    -	Lista de Medicamentos
        -	Permitir que o usuário consiga visualizar o Horário das medicações mais próximas
        -	Horário - Medicações
        -	Alertas de dose diária de medicamentos a serem ingeridos no dia, no qual são essenciais ao usuário e para quem ele é vinculado com notificação duplicada
    -	Prato do dia
        -	pressão-alta, diabetes etc., caso houver
    -	Painel de Monitoramento
        -	Essa funcionalidade possui como objetivo fazer com o usuário consiga visualizar, baixar e compartilhar o Relatório Semanal
- Responsável/Cuidador: 
- Itens do Menu principal
    -	Produtos com validade próxima
        -	Essa funcionalidade permite que o usuário responsável consiga visualizar os alimentos com validade próxima da pessoa que ele é responsável
    -	Horário de ingestão de Medicamentos
        -	Essa funcionalidade permite que o usuário responsável consiga visualizar o horário de ingestão de medicamentos da pessoa que ele é responsável por cuidar
        -	Horário de ingestão de Medicamentos
    -	Painel de Monitoramento
        -	Essa funcionalidade possui como objetivo fazer com o usuário consiga visualizar, baixar e compartilhar o Relatório Semanal.
- Instituição de Longa Permanência (Asilos): 
- Itens do Menu principal
    -	Adicionar Produtos
        -	Essa funcionalidade permite que o usuário consiga adicionar produtos em uma despensa virtual totalmente dinâmica, as sub-funcionalidades dentro dessa seção são:
        -	A adição de produtos é feita por meio de leitura de nota fiscal ou da embalagem do produto usando a tecnologia de (OCR)
    -	Ler Lista
        -	Permitir que o usuário consiga visualizar os produtos adicionados e caso ele achar necessário fazer a edição do nome e validade do elemento ou exclusão dele
    -	Visualizar despensa atual
        -	Permitir que o usuário consiga visualizar os produtos com validade próxima
    -	Visualizar os produtos com validade próxima
        -	Permitir que o usuário consiga visualizar o Painel de Monitoramento
        -	Ver, baixar e compartilhar relatório
    -	Adicionar medicamentos
    -	Essa funcionalidade permite que o usuário consiga adicionar medicamentos em uma despensa virtual totalmente dinâmica, as sub-funcionalidades dentro dessa seção são:
    -	Permitir que o usuário consiga visualizar os medicamentos adicionados e caso ele achar necessário fazer a edição do nome, “para quem”, e horário de consumo do elemento ou exclusão dele
    -	Lista de Medicamentos
        -	Permitir que o usuário consiga visualizar o Horário das medicações mais próximas
    -	Horário - Medicações
        -	Alertas de dose diária de medicamentos a serem ingeridos no dia, no qual são essenciais ao usuário e para quem é responsável por ele (notificação duplicada)
    -	Prato do dia
        -	Sugere pratos para que os usuários possam fazer baseadas nas restrições, como pressão-alta, diabetes etc., caso houver
    -	Doação
        -	Permite que o responsável da instituição possa visualizar estabelecimentos parceiros que poderiam atender possíveis solicitações de doação
    -	Lista de estabelecimentos parceiros 
    -	Fazer pedido
        -	Campo de mensagem para fazer essa solicitação que chegará ao dado estabelecimento (Instituição com fins lucrativos/ICFL) via e-mail.
    -	Painel de Monitoramento
        -	Essa funcionalidade possui como objetivo fazer com o usuário consiga visualizar, baixar e compartilhar o Relatório semanal



## 4. Conclusão
Ao longo do desenvolvimento do presente trabalho e com base nos objetivos estabelecidos é possível considerar que a integração dos recursos de delimitação, processamento de imagem e tratamento de texto podem contribuir para a criação de uma ferramenta capaz de auxiliar no gerenciamento de alimentos e medicação de pessoas idosas.

