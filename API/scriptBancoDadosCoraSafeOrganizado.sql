--TABELAS E ATRIBUTOS
--TABELA USUARIO
CREATE TABLE usuario(
	usuarioID bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
	nomeUsuario VARCHAR(150) NOT NULL, 
	dataNascimentoUsuario VARCHAR(12) NOT NULL,
	cpfUsuario VARCHAR(150) NOT NULL,
	tipoUsuario VARCHAR(30) NOT NULL,  
	emailUsuario VARCHAR(150) NOT NULL, 
	emailFamiliar VARCHAR(150) NOT NULL,
	senha VARCHAR(150) NOT NULL, 
	sexo VARCHAR(20), 
	telefone VARCHAR(20) NOT NULL,
	restricaoAlimentar VARCHAR(10)
);

--TABELA USUARIO FAMILIAR
CREATE TABLE usuario_familiar(
	idUsuarioFamiliar bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, 
	nome VARCHAR(150) NOT NULL, 
	dataNascimento VARCHAR(12) NOT NULL,
	cpf VARCHAR(14) NOT NULL,
	tipoUsuario  VARCHAR(30),
	senha VARCHAR(150) NOT NULL, 
	sexo VARCHAR(20),  
	telefone VARCHAR(20) NOT NULL,
	emailFamiliar VARCHAR(120) NOT NULL,
	idUsuarioComumFK INT
);


--TABELA TIPO RESTRICAO
--ATRIBUTOS: idRestricao, idUsuario_fk, idISFL_fk, nomeRestricao
CREATE TABLE tipo_restricao(
	idRestricao bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, 
	nomeRestricao VARCHAR(150) NOT NULL	
);


CREATE TABLE restricao_usuario(
	idRestricao_usuario bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
	idResticao INT,
	idUsuario_fk INT
);


--TABELA PRODUTO
CREATE TABLE produto(
	idProduto bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
	idUsuario_fk INT REFERENCES usuario(usuarioID),
	idISFL_fk INT REFERENCES ISFL(idISFL),
	nomeProduto VARCHAR(150) NOT NULL,
	validadeProduto VARCHAR(20),
	statusProduto BOOL,
	dataConsumo DATE
);


--TABELA MEDICAMENTO
--ATRIBUTOS: idMedicamento, idUsuario_fk, idISFL_fk, nomeMedicamento, validadeMedicamento, horarioMedicamentoIntervalo
CREATE TABLE medicamento(
	idMedicamento bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
	idUsuario_fk INT REFERENCES usuario(usuarioID),
	idISFL_fk INT REFERENCES ISFL(idISFL),
	nomeMedicamento VARCHAR(150) NOT NULL,
	validadeMedicamento VARCHAR(20),
	para VARCHAR(100),
	horarioMedicamentoIntervalo INT
);


--TABELA INSTITUICAO ISFL
--ATRIBUTOS: idISFL, nomeISFL, nomeResponsavel, emailISFL, cpfResponsavel, tipoRestricao, telefoneISFl
CREATE TABLE ISFL(
	idISFL bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, 
	nomeISFL VARCHAR(150) NOT NULL, 
	nomeResponsavel VARCHAR(150) NOT NULL, 
	cnpj VARCHAR(150) NOT NULL, 
	telefoneISFL VARCHAR(20) NOT NULL,
	emailISFL VARCHAR(20) NOT NULL,
	tipoUsuario VARCHAR(30),
	senha VARCHAR(20) NOT NULL,
	restricaoAlimentar BOOLEAN
);

--TABELA INSTITUICAO ICFL
--ATRIBUTOS: idICFL, nomeICFL, telefoneICFL, emailICFl
CREATE TABLE ICFL(
	idICFL bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
	nomeICFL VARCHAR(100) NOT NULL,
	telefoneICFL VARCHAR(20) NOT NULL,
	emailICFl VARCHAR(100) NOT NULL
);


--TABELA DOACAO
	--ATRIBUTOS: idDoacao, idISFL_fk, idICFL_fk, statusSolicitcao, dataSolicitacao
CREATE TABLE doacao(
	idDoacao bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, 
	idISFL_fk INT, 
	idICFL_fk INT, 
	mensagemSolicitacao VARCHAR(700),
	statusSolicitacao VARCHAR(150), 
	dataSolicitacao VARCHAR(12),
	emailISFL_fk VARCHAR(150),
	emailICFL_fk VARCHAR(150)
);


--TABELA NOTIFICACAO
--ATRIBUTOS: idNotificacao, idUsuario_fk, idUsuarioFamiliar_fk, idISFL_fk, mensage, status, dataCriacao
CREATE TABLE notificacao(
	idNotificacao SERIAL PRIMARY KEY, 
	idUsuario_fk INT, 
	idUsuarioFamiliar_fk INT,--ainda não sei se mantenho ou não
	idISFL_fk INT,
	mensagem VARCHAR(300), 
	status VARCHAR(100), 
	dataCriacao DATE
);


CREATE TABLE relatorioSemanal(
	idSemana bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
	idUsuario_fk INT, 
	idUsuarioFamiliar_fk INT,--ainda não sei se mantenho ou não
	idISFL_fk INT,
	inicioSemana VARCHAR(20),
	finalSemana VARCHAR(20),
	segunda INT,
	terca INT,
	quarta INT,
	quinta INT,
	sexta INT,
	sabado INT,
	domingo INT
);


--tabela de sugestão de pratos
CREATE TABLE sugestaoPrato(
	idPrato bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
	nomePrato VARCHAR(200),
	descricao VARCHAR(300),
	restricao VARCHAR(300),
	linkprato TEXT
);

create table sugestao_prato_usuario(
	idSugestaoPratoUsuario bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
	idPrato INT,
	idUsuario_fk INT,
	status VARCHAR(50),
	dataCriacao TIMESTAMP
);


create table sugestao_prato_isfl(
	idSugestaoPratoUsuario bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
	idPrato INT,
	idisfl_fk INT,
	status VARCHAR(50),
	dataCriacao TIMESTAMP
);

CREATE TABLE relatorioSemanalSugestaoPrato(
	idSemana bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
	idUsuario_fk INT, 
	idUsuarioFamiliar_fk INT,
	idISFL_fk INT,
	inicioSemana VARCHAR(20),
	finalSemana VARCHAR(20),
	segunda INT,
	terca INT,
	quarta INT,
	quinta INT,
	sexta INT,
	sabado INT,
	domingo INT
);


CREATE TABLE notificacaoVinculo(
	idNotificacaoVinculo SERIAL PRIMARY KEY, 
	idUsuario_fk INT, 
	idUsuarioFamiliar_fk INT,
	mensagem VARCHAR(300), 
	status VARCHAR(100), 
	dataCriacao DATE
);


--INSERTS
--usuario comum (idoso)
INSERT INTO usuario (nomeUsuario, dataNascimentoUSuario, cpfUsuario, tipoUsuario, emailUsuario, emailFamiliar, senha, sexo, telefone, restricaoAlimentar)
VALUES ('catarine', '2001/12/03', '12345678912', 'Idoso', 'catatat', '1234444', 'FEMININO', '90000', TRUE);

INSERT INTO usuario (nomeUsuario, dataNascimentoUSuario, cpfUsuario, tipoUsuario, emailUsuario, emailFamiliar, senha, sexo, telefone, restricaoAlimentar)
VALUES ('catarine', '2001/12/03', '12345678912', 'Idoso', 'catatat', '1234444', 'FEMININO', '90000', TRUE);
INSERT INTO usuario (idUsuario, nomeUsuario, dataNascimentoUSuario, cfpUsuario, tipoUsuario, emailUsuario, senha, sexo, telefone)
VALUES (5, 'catarine', '2001/12/03', '12345678912', TRUE, 'catatat', '1234444', 'FEMININO', '90000');


--usuarios cenario da ia: usuario comum (idoso)
INSERT INTO usuario (nomeUsuario, dataNascimentoUSuario, cpfUsuario, tipoUsuario, emailUsuario, emailFamiliar, senha, sexo, telefone, restricaoAlimentar)
VALUES ('José Carlos Ribeiro', '14/03/1948', '529.982.247-25', 'Idoso', 'ose.id02@example.test', 'rafael.fr02@example.test','1234444', 'Masculino', '(00) 90000-0002', 'Sim');
INSERT INTO usuario (nomeUsuario, dataNascimentoUSuario, cpfUsuario, tipoUsuario, emailUsuario, emailFamiliar, senha, sexo, telefone, restricaoAlimentar)
VALUES ('Maria do Carmo Souza', '09/11/1951', '111.444.777-35', 'Idoso', 'maria.id03@example.test', 'patricia.fr03@example.test','1234', 'Feminino', '00) 90000-0003', 'Sim');
INSERT INTO usuario (nomeUsuario, dataNascimentoUSuario, cpfUsuario, tipoUsuario, emailUsuario, emailFamiliar, senha, sexo, telefone, restricaoAlimentar)
VALUES ('Antônio Pedro Lima', '17/01/1947', '123.456.789-09', 'Idoso', 'antonio.id04@example.test', 'eduardo.fr04@example.test','1234', 'Masculino', '(00) 90000-0004', 'Sim');
INSERT INTO usuario (nomeUsuario, dataNascimentoUSuario, cpfUsuario, tipoUsuario, emailUsuario, emailFamiliar, senha, sexo, telefone, restricaoAlimentar)
VALUES ('Lúcia Helena Costa', '30/06/1953','321.654.987-91', 'Idoso', 'lucia.id05@example.test', 'fernanda.fr05@example.test','1234', 'Feminino', '(00) 90000-0005', 'Sim');

--usuario familiar
INSERT INTO usuario_familiar(nome, dataNascimento, cpf, tipoUsuario, senha, sexo, telefone, emailFamiliar, idUsuarioComumFK) 
VALUES ('c', '1972/08/27', '123456789', 'Responsável', '123', 'masculino', '12900000', 'cat@', 18);
INSERT INTO usuario_familiar(nome, dataNascimento, cpf, tipoUsuario, senha, sexo, telefone, emailFamiliar, idUsuarioComumFK) 
VALUES ('Maria Marlene', '1972/08/27', '123456789', 'Responsável', '123390', 'masculino', '12900000', 'mariamarlene@', 17);

--usuarios cenario ia: usuario familiar
INSERT INTO usuario_familiar(nome, dataNascimento, cpf, tipoUsuario, senha, sexo, telefone, emailFamiliar, idUsuarioComumFK)
VALUES ('Rafael Ribeiro', '12/12/1977','246.813.579-28', 'Responsavel','1234', 'Masculino', '(00) 91111-0002', 'rafael.fr02@example.test', 60);
INSERT INTO usuario_familiar(nome, dataNascimento, cpf, tipoUsuario, senha, sexo, telefone, emailFamiliar, idUsuarioComumFK)
VALUES ('Patrícia Souza', '28/02/1982','135.792.468-28', 'Responsavel','1234', 'Feminino', '(00) 91111-0003', 'patricia.fr03@example.test', 61);
INSERT INTO usuario_familiar(nome, dataNascimento, cpf, tipoUsuario, senha, sexo, telefone, emailFamiliar, idUsuarioComumFK)
VALUES ('Eduardo Lima', '19/09/1979','482.159.360-24', 'Responsavel','1234', 'Masculino', '(00) 91111-0004', 'eduardo.fr04@example.test', 62);
INSERT INTO usuario_familiar(nome, dataNascimento, cpf, tipoUsuario, senha, sexo, telefone, emailFamiliar, idUsuarioComumFK)
VALUES ('Fernanda Costa', '03/04/1985','714.036.852-07', 'Responsavel','1234', 'Feminino', '(00) 91111-0005', 'fernanda.fr05@example.test', 63);

--tipo  restricao
INSERT INTO tipo_restricao (nomeRestricao) VALUES ('Pressão Alta');
INSERT INTO tipo_restricao (nomeRestricao) VALUES ('Diabetes');
INSERT INTO tipo_restricao (nomeRestricao) VALUES ('Osteoporose');
INSERT INTO tipo_restricao (nomeRestricao) VALUES ('Doença Ocular');
INSERT INTO tipo_restricao (nomeRestricao) VALUES ('Doença Cardíaca');


--produtos
INSERT INTO produto (idUsuario_fk, idISFL_fk, nomeProduto, validadeProduto)
VALUES (1, NULL, 'alface', '2026/10/21');
INSERT INTO produto (idUsuario_fk, idISFL_fk, nomeProduto, validadeProduto)
VALUES (NULL, 1, 'melancia', '2026/10/21');
INSERT INTO produto (idProduto, idUsuario_fk, idISFL_fk, nomeProduto, validadeProduto)
VALUES (9, 5, NULL, 'morango', '2026/10/21');


--medicamentos
INSERT INTO medicamento(idUsuario_fk, idISFL_fk, nomeMedicamento, validadeMedicamento, horarioMedicamentoIntervalo) 
VALUES (1, NULL, 'Dipirona', '2026/12/31', 8);


--ISFL
INSERT INTO ISFL(nomeISFL, nomeResponsavel, cnpj, telefoneISFL, emailISFL, tipoUsuario, senha, restricaoAlimentar) 
VALUES ('asilo recanto do vovo', 'amélia', '100990900000' , '0000000-0000','amelia123@', 'Instituição','12345678', TRUE);

--usuario cenario ia: ISFL
INSERT INTO ISFL(nomeISFL, nomeResponsavel, cnpj, telefoneISFL, emailISFL, tipoUsuario, senha, restricaoAlimentar) 
VALUES ('Associação Bem Cuidar', 'Sônia Ferreira', '11222333000181' , '(00) 92222-0002', 'contato.isfl02@example.test', 'Instituição', 'sonia123@', true);

--ICFL
INSERT INTO ICFL(nomeICFL, telefoneICFL, emailICFl) 
VALUES ('farmalar', '999999999', 'cora.safequalitylife@gmail.com');
INSERT INTO ICFL(nomeICFL, telefoneICFL, emailICFl) 
VALUES ('prefeitura', '999999999', 'cora.safequalitylife@gmail.com');
INSERT INTO ICFL(nomeICFL, telefoneICFL, emailICFl) 
VALUES ('mercado', '999999999', 'cora.safequalitylife@gmail.com');
INSERT INTO ICFL(nomeICFL, telefoneICFL, emailICFl) 
VALUES ('horta', '999999999', 'cora.safequalitylife@gmail.com');


--notificacao
INSERT INTO notificacao (idNotificacao, idUsuario_fk, idUsuarioFamiliar_fk, idISFL_fk, mensagem, status, dataCriacao) VALUES (01, 3, 70, 310, 'Produto couve vence em 2 dias', TRUE, '2026/04/21');

--doacao
INSERT INTO doacao(idISFL_fk, idICFL_fk, mensagemSolicitacao, statusSolicitacao, dataSolicitacao) 
VALUES (1, 1, 'Olá, tudo bem? Gostariamos de solicitar alguns medicamentos, seria possível?', 'andamento','2026/12/31');

--sugestao prato
INSERT INTO sugestaoPrato (nomePrato,descricao, restricao, status) 
VALUES ('Quibe de vegetais assado','arroz, feijão', 'Diabetes');


--CONSULTAS
SELECT * FROM notificacao;
SELECT * FROM tipo_restricao;
select * from usuario;

SELECT 
    u.usuarioID,
    u.nomeUsuario,
    u.dataNascimentoUsuario,
    u.emailUsuario,
    u.telefone,
    u.restricaoAlimentar
FROM usuario u
INNER JOIN usuario_familiar uf
    ON uf.idUsuarioComumFK = u.usuarioID
WHERE uf.emailFamiliar = 'mariamarlene@';

SELECT * FROM usuario_familiar;
SELECT * FROM tipo_restricao;
SELECT * FROM usuario;
SELECT * FROM tipo_restricao;

SELECT p.*
FROM produto p
INNER JOIN usuario_familiar uf
    ON p.idUsuario_fk = uf.idUsuarioComumFK
WHERE p.idUsuario_fk = 17;

SELECT * FROM produto;
WHERE idusuario_fk = 17;


SELECT * FROM produto
where idUsuario_fk = 3;
select * from medicamento;

SELECT * FROM ISFL;
SELECT * FROM ICFL;

SELECT * FROM doacao;

SELECT * FROM usuario;

TRUNCATE TABLE notificacao RESTART IDENTITY;

SELECT * FROM relatorioSemanal;


select * from medicamento;
select * from produto;

SELECT * FROM sugestaoPrato;
SELECT * FROM tipo_restricao;

select * from sugestao_prato_usuario;
select * from produto;

select * from sugestaoprato;

select * from doacao;
select * from notificacao;
select * from sugestao_prato_isfl;
select * from produto where idISFL_fk = 1;
select * from ICFL;

select * from relatorioSemanalSugestaoPrato;
select * from doacao;

select * from notificacao;
SELECT mensagem
FROM notificacao
WHERE id_fk = 1;

SELECT * FROM vinculo_usuarioFamiliar_usuarioIdoso;
select * from vinculo_usuariofamiliar_usuarioidoso;
select * from vinculo_usuarioFamiliar_usuarioIdoso;
SELECT *
FROM "vinculo_usuarioFamiliar_usuarioIdoso";

select * from usuario;
select * from produto;
select * from medicamento where idISFL_fk=3;
select * from notificacaoVinculo;
select nome, tipoUsuario, idUsuarioComumFK from usuario_familiar where idUsuarioFamiliar = 34;
select * from usuario_familiar;


ALTER TABLE notifi
ADD COLUMN nome_do_campo TIPO_DO_DADO;

select * from pro
select * from medicamento;
select * from isfl;

SELECT current_database(), current_schema();
SELECT column_name
FROM information_schema.columns
WHERE table_schema = 'public'
AND table_name = 'ISFL';

select * from notificacaovinculo;




