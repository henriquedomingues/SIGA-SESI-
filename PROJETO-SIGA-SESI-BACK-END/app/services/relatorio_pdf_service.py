from datetime import datetime
from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pathlib import Path
import reportlab
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether


def gerar_relatorio(sala, rows, periodo, aluno_nome=None, publico="professor"):
    fonts = Path(reportlab.__file__).parent / 'fonts'
    if 'SigaVera' not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont('SigaVera', str(fonts / 'Vera.ttf')))
        pdfmetrics.registerFont(TTFont('SigaVeraBold', str(fonts / 'VeraBd.ttf')))
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=(297*mm, 210*mm), leftMargin=16*mm, rightMargin=16*mm, topMargin=16*mm, bottomMargin=17*mm, title='Relatório de atividades - SIGA SESI')
    styles = getSampleStyleSheet()
    styles['Heading2'].fontName = 'SigaVeraBold'
    styles.add(ParagraphStyle(name='TituloSiga', parent=styles['Title'], fontName='SigaVeraBold', fontSize=20, leading=25, textColor=colors.HexColor('#bd1e32'), alignment=0))
    styles.add(ParagraphStyle(name='CelulaSiga', fontName='SigaVera', fontSize=8, leading=11, wordWrap='CJK'))
    styles.add(ParagraphStyle(name='CabSiga', parent=styles['CelulaSiga'], fontName='SigaVeraBold', textColor=colors.white))
    styles.add(ParagraphStyle(name='InfoSiga', parent=styles['Normal'], fontName='SigaVera', fontSize=9, leading=13, textColor=colors.HexColor('#655e62')))
    def p(value, style='CelulaSiga'):
        return Paragraph(escape(str(value if value is not None and value != '' else '-')).replace('\n', '<br/>'), styles[style])
    def data(value):
        if value is None: return '-'
        if isinstance(value, str):
            try: value = datetime.fromisoformat(value.replace('Z', '+00:00'))
            except ValueError: return value
        return value.strftime('%d/%m/%Y %H:%M')
    titulo = 'Relatório individual' if aluno_nome else 'Relatório da turma'
    story = [Paragraph('SIGA SESI', styles['TituloSiga']), Spacer(1,4*mm), Paragraph(titulo, styles['Heading2']),
             p(f"Turma: {sala['nome']} | Ano letivo: {sala['anoLetivo']} | Período: {periodo}", 'InfoSiga'),
             p(f"Aluno: {aluno_nome or 'Todos os alunos'} | Registros: {len(rows)} | Gerado em: {datetime.now().strftime('%d/%m/%Y %H:%M')}", 'InfoSiga'), Spacer(1,5*mm)]
    grades = [float(r['nota']) for r in rows if r['nota'] is not None]
    summary = f"Atividades: {len({r['atividadeId'] for r in rows})} | Entregues: {sum(bool(r['entregue']) for r in rows)} | Pendentes: {sum(not r['entregue'] for r in rows)} | Atrasadas: {sum(bool(r['entregue']) and bool(r['atrasada']) for r in rows)} | Média: {sum(grades)/len(grades):.2f}" if grades else f"Atividades: {len({r['atividadeId'] for r in rows})} | Entregues: {sum(bool(r['entregue']) for r in rows)} | Pendentes: {sum(not r['entregue'] for r in rows)} | Atrasadas: {sum(bool(r['entregue']) and bool(r['atrasada']) for r in rows)} | Média: -"
    story += [p(summary, 'InfoSiga'), Spacer(1,5*mm)]
    if not rows: story.append(p('Nenhuma atividade encontrada para os filtros selecionados.'))
    # One table per record keeps long notes splittable between pages and avoids excessively tall table rows.
    for row in rows:
        status = 'Entregue com atraso' if row['entregue'] and row['atrasada'] else 'Entregue' if row['entregue'] else 'Pendente'
        table = Table([[p('ALUNO', 'CabSiga'), p('ATIVIDADE', 'CabSiga'), p('SITUAÇÃO', 'CabSiga'), p('NOTA', 'CabSiga'), p('DIVULGADA', 'CabSiga')],
                       [p(row['aluno']), p(row['atividade']), p(status), p(row['nota']), p('Sim' if row['notaDivulgada'] else 'Não')]], colWidths=[48*mm, 78*mm, 45*mm, 20*mm, 25*mm], repeatRows=1, hAlign='LEFT')
        table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#b92032')),('BACKGROUND',(0,1),(-1,-1),colors.HexColor('#f8f5f5')),('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),6),('GRID',(0,0),(-1,-1),0.3,colors.HexColor('#e6dfe1'))]))
        story.append(KeepTogether([table, Spacer(1,2*mm), p(f"Matéria: {row['materia']} | Professor: {row.get('professor') or '-'} | Publicação: {data(row['data'])} | Prazo: {data(row['prazo'])} | Envio: {data(row['dataEnvio'])}", 'InfoSiga'), Spacer(1,1*mm), p('Descrição: '+str(row['descricao'] or '-')), p('Observação do aluno: '+str(row['observacaoAluno'] or '-')), p('Comentário ao aluno: '+str(row['comentarioProfessor'] or '-')), p('Anotação privada: '+str(row['anotacaoPrivada'] or '-')), Spacer(1,5*mm)]))
    def footer(canvas, document):
        canvas.setFont('SigaVera', 8); canvas.setFillColor(colors.HexColor('#81777b'))
        canvas.drawString(16*mm, 9*mm, f'SIGA SESI | Relatório da {publico} - uso restrito' if publico == 'coordenação' else 'SIGA SESI | Relatório do professor - uso restrito')
        canvas.drawRightString(281*mm, 9*mm, f'Página {document.page}')
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return buffer.getvalue()
