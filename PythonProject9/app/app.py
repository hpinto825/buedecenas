import os
from flask import Flask, render_template
import db

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, 'templates')

APP = Flask(__name__, template_folder=TEMPLATE_DIR)

@APP.route('/')
def index():
    return """
    <!DOCTYPE html>
    <html lang="pt">
    <head>
        <meta charset="UTF-8">
        <title>Menu de Consultas SQL</title>
    </head>
    <body>
        <h1>Consultas da Base de Dados</h1>
        <ul>
            <li><a href="/1">1 - Nome do curso e ciclo de estudos</a></li>
            <li><a href="/2">2 - Cursos com mais de 500 alunos</a></li>
            <li><a href="/3">3 - Cursos com mais de 70% de mulheres</a></li>
            <li><a href="/4">4 - Cursos de Matemática no regime público</a></li>
            <li><a href="/5">5 - Cursos com mais de 200 estudantes estrangeiros</a></li>
            <li><a href="/6">6 - Cursos de Artes e humanidades em 2019/2020</a></li>
            <li><a href="/7">7 - Cursos de Engenharia com mais de 20% de bolseiros</a></li>
            <li><a href="/8">8 - Total de cursos e alunos por estabelecimento</a></li>
            <li><a href="/9">9 - Cursos de áreas onde todos têm menos de 100 estrangeiros</a></li>
            <li><a href="/10">10 - Percentagem de estrangeiros por curso (> 100 alunos)</a></li>
        </ul>
    </body>
    </html>
    """

@APP.route('/1')
def pergunta1():
    data = db.execute('''
        SELECT Curso, Ciclo
        FROM CURSO
        ORDER BY Curso ASC
    ''').fetchall()
    return render_template('template1.html', data=data)

@APP.route('/2')
def pergunta2():
    data = db.execute('''
        SELECT Curso, Ciclo, Total
        FROM CURSO
        WHERE Total > 500
        ORDER BY Total DESC
    ''').fetchall()
    return render_template('template2.html', data=data)

@APP.route('/3')
def pergunta3():
    data = db.execute('''
        SELECT CodigoCurso, Curso, Mulheres, Total
        FROM CURSO
        WHERE Mulheres > (Total * 0.7)
        ORDER BY CodigoCurso DESC
    ''').fetchall()
    return render_template('template3.html', data=data)

@APP.route('/4')
def pergunta4():
    data = db.execute('''
        SELECT C.Curso, E.Estabelecimento, M.Municipio
        FROM CURSO C
        JOIN UNIDADE_ORG U ON C.CodigoUO = U.CodigoUO
        JOIN ESTABELECIMENTO E ON U.CodigoEst = E.CodigoEst
        JOIN MUNICIPIO M ON U.CodigoMunicipio = M.CodigoMunicipio
        WHERE E.Regime = 'Público'
          AND C.Curso LIKE 'Matemática%'
        ORDER BY E.Estabelecimento ASC, M.Municipio ASC
    ''').fetchall()
    return render_template('template4.html', data=data)

@APP.route('/5')
def pergunta5():
    data = db.execute('''
        SELECT C.Curso, E.Estabelecimento, M.Municipio, D.Distrito, C.Estrangeiro
        FROM CURSO C
        JOIN UNIDADE_ORG U ON C.CodigoUO = U.CodigoUO
        JOIN ESTABELECIMENTO E ON U.CodigoEst = E.CodigoEst
        JOIN MUNICIPIO M ON U.CodigoMunicipio = M.CodigoMunicipio
        JOIN DISTRITO D ON M.CodigoDistrito = D.CodigoDistrito
        WHERE C.Estrangeiro > 200
        ORDER BY C.Estrangeiro DESC
    ''').fetchall()
    return render_template('template5.html', data=data)

@APP.route('/6')
def pergunta6():
    data = db.execute('''
        SELECT DISTINCT curso
        FROM curso
        NATURAL JOIN area_detalhada
        NATURAL JOIN area_especifica
        NATURAL JOIN area_formacao
        WHERE area_formacao.Area = 'Artes e humanidades'
          AND curso.ano = '2019/2020'
        ORDER BY curso ASC
    ''').fetchall()
    return render_template('template6.html', data=data)

@APP.route('/7')
def pergunta7():
    data = db.execute('''
        SELECT C.Curso, E.Estabelecimento, M.Municipio, C.Bolseiro, C.Total
        FROM CURSO C
        JOIN UNIDADE_ORG U ON C.CodigoUO = U.CodigoUO
        JOIN ESTABELECIMENTO E ON U.CodigoEst = E.CodigoEst
        JOIN MUNICIPIO M ON U.CodigoMunicipio = M.CodigoMunicipio
        JOIN AREA_DETALHADA AD ON C.CodigoAreaDetalhada = AD.CodigoAreaDetalhada
        JOIN AREA_ESPECIFICA AE ON AD.CodigoAreaEspecifica = AE.CodigoAreaEspecifica
        JOIN AREA_FORMACAO AF ON AE.CodigoArea = AF.CodigoArea
        WHERE AF.Area LIKE 'Engenharia%'
          AND C.Bolseiro > (C.Total * 0.2)
        ORDER BY C.Bolseiro DESC
    ''').fetchall()
    return render_template('template7.html', data=data)

@APP.route('/8')
def pergunta8():
    data = db.execute('''
        SELECT E.Estabelecimento, 
               COUNT(C.CodigoCurso) AS TotalCursos, 
               SUM(C.Total) AS TotalAlunos
        FROM ESTABELECIMENTO E
        JOIN UNIDADE_ORG U ON E.CodigoEst = U.CodigoEst
        JOIN CURSO C ON U.CodigoUO = C.CodigoUO
        GROUP BY E.CodigoEst, E.Estabelecimento
        ORDER BY TotalAlunos DESC
    ''').fetchall()
    return render_template('template8.html', data=data)

@APP.route('/9')
def pergunta9():
    data = db.execute('''
        SELECT C.Curso, E.Estabelecimento, AF.Area
        FROM CURSO C
        JOIN UNIDADE_ORG U ON C.CodigoUO = U.CodigoUO
        JOIN ESTABELECIMENTO E ON U.CodigoEst = E.CodigoEst
        JOIN AREA_DETALHADA AD ON C.CodigoAreaDetalhada = AD.CodigoAreaDetalhada
        JOIN AREA_ESPECIFICA AE ON AD.CodigoAreaEspecifica = AE.CodigoAreaEspecifica
        JOIN AREA_FORMACAO AF ON AE.CodigoArea = AF.CodigoArea
        WHERE AF.CodigoArea NOT IN (
            SELECT AE2.CodigoArea
            FROM CURSO C2
            JOIN AREA_DETALHADA AD2 ON C2.CodigoAreaDetalhada = AD2.CodigoAreaDetalhada
            JOIN AREA_ESPECIFICA AE2 ON AD2.CodigoAreaEspecifica = AE2.CodigoAreaEspecifica
            WHERE C2.Estrangeiro >= 100
        )
        ORDER BY C.Curso ASC
    ''').fetchall()
    return render_template('template9.html', data=data)

@APP.route('/10')
def pergunta10():
    data = db.execute('''
        SELECT M.Municipio, 
               E.Estabelecimento, 
               C.Curso,
               ROUND((C.Estrangeiro * 100.0) / C.Total, 2) AS PercentagemEstrangeiros
        FROM CURSO C
        JOIN UNIDADE_ORG U ON C.CodigoUO = U.CodigoUO
        JOIN ESTABELECIMENTO E ON U.CodigoEst = E.CodigoEst
        JOIN MUNICIPIO M ON U.CodigoMunicipio = M.CodigoMunicipio
        WHERE C.Total > 100
        ORDER BY PercentagemEstrangeiros DESC
    ''').fetchall()
    return render_template('template10.html', data=data)



# TODO 
# ...
