from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak

OUT = 'output/pdf/informe-devops-pase.pdf'
doc = SimpleDocTemplate(OUT, pagesize=A4, rightMargin=1.7*cm, leftMargin=1.7*cm,
                        topMargin=1.6*cm, bottomMargin=1.5*cm)
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='Cover', parent=styles['Title'], alignment=TA_CENTER,
                          fontSize=24, leading=30, textColor=colors.HexColor('#232051'), spaceAfter=18))
styles.add(ParagraphStyle(name='Sub', parent=styles['Normal'], alignment=TA_CENTER,
                          fontSize=12, leading=17, textColor=colors.HexColor('#586174')))
styles.add(ParagraphStyle(name='H', parent=styles['Heading2'], fontSize=15, leading=19,
                          textColor=colors.HexColor('#232051'), spaceBefore=12, spaceAfter=7))
styles.add(ParagraphStyle(name='Small', parent=styles['Normal'], fontSize=9, leading=12))
styles.add(ParagraphStyle(name='Box', parent=styles['Normal'], fontSize=10, leading=14,
                          backColor=colors.HexColor('#fff8e6'), borderColor=colors.HexColor('#e2b84c'),
                          borderWidth=0.6, borderPadding=8, spaceBefore=7, spaceAfter=8))

def P(text, style='Normal'):
    return Paragraph(text, styles[style])

def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(colors.HexColor('#6b7280'))
    canvas.drawString(1.7*cm, .8*cm, 'IS-505 · Examen práctico DevOps · Pase')
    canvas.drawRightString(A4[0]-1.7*cm, .8*cm, f'Página {doc.page}')
    canvas.restoreState()

story = []
story += [Spacer(1, 2.2*cm), P('Informe práctico de DevOps', 'Cover'),
          P('Pase · Eventos y entradas QR', 'Sub'), Spacer(1, .5*cm),
          P('Proyecto: <a href="https://github.com/israelgo93/is505-qr/tree/examen">israelgo93/is505-qr · rama examen</a>', 'Sub'),
          P('Commit de la mejora: <b>760df94</b>', 'Sub'), Spacer(1, 1.2*cm),
          P('Documento preparado para completar con las evidencias del entorno del estudiante.', 'Box'),
          PageBreak()]

story += [P('1. Identificación y alcance', 'H'),
 P('La aplicación gestiona eventos, emite entradas con código QR y controla el ingreso de participantes. La versión de partida usa Node.js, una API en <font name="Courier">/api/workspace</font> y PostgreSQL de Supabase en el esquema <font name="Courier">pase</font>.'),
 P('<b>Relación de datos:</b> <font name="Courier">pase.tickets.eventId</font> referencia a <font name="Courier">pase.events.id</font>; ambas tablas se aíslan adicionalmente por el campo <font name="Courier">space</font>. Así, cada entrada pertenece a un evento del mismo espacio.'),
 P('<b>Regla demostrada:</b> un código ya marcado como ingresado no puede validarse una segunda vez. La interfaz muestra “Se rechazó el segundo ingreso”.'),
 P('Enlaces que deben quedar accesibles antes de entregar: repositorio, ejecución de GitHub Actions, URL de Vercel y video no listado/Drive con permiso de lectura.'),
 P('2. Aplicación local y Supabase', 'H'),
 P('Ejecutar el script <font name="Courier">supabase/migrations/20261216161000_esquema_qr.sql</font> en un proyecto Supabase vacío. Configurar solo localmente <font name="Courier">SUPABASE_URL</font> y <font name="Courier">SUPABASE_PUBLISHABLE_KEY</font>. Después ejecutar:'),
 P('<font name="Courier">npm ci<br/>npm test<br/>npm run build<br/>npm start</font>'),
 P('Crear un evento ficticio, emitir una entrada, copiar el código QR, registrar el primer ingreso y repetirlo. Capturar: (a) formulario, (b) respuesta de la API, y (c) filas de <font name="Courier">pase.events</font> y <font name="Courier">pase.tickets</font> en Supabase.'),
 P('Evidencia local automatizada disponible: <b>5 pruebas aprobadas, 0 fallos</b>; la prueba propia verifica aforo completo y códigos QR duplicados.', 'Box'),
 P('3. Contenedor local', 'H'),
 P('Construir y ejecutar con: <font name="Courier">docker build -t pase-devops .</font> y <font name="Courier">docker run --name pase-devops -p 3000:3000 --env-file .env.local pase-devops</font>. Detener y volver a iniciar el contenedor. Como Supabase es el almacenamiento externo, el mismo evento/entrada debe seguir visible.'),
 PageBreak()]

story += [P('4. Integración continua', 'H'),
 P('El workflow <font name="Courier">.github/workflows/ci-cd.yml</font> se activa en cada push y pull request a <font name="Courier">examen</font> o <font name="Courier">main</font>. Ejecuta <font name="Courier">npm ci</font>, <font name="Courier">npm test</font>, <font name="Courier">npm run build</font> y la construcción de la imagen Docker.'),
 P('La prueba añadida en <font name="Courier">pase-rules.test.mjs</font> cubre dos reglas del dominio. Si falla cualquier paso del job <font name="Courier">verify</font>, el job <font name="Courier">deploy</font> no se ejecuta porque depende de él.'),
 P('5. Despliegue continuo', 'H'),
 P('Crear un proyecto Vercel vinculado al repositorio y configurar como variables de producción <font name="Courier">SUPABASE_URL</font> y <font name="Courier">SUPABASE_PUBLISHABLE_KEY</font>. Para el despliegue por GitHub Actions, registrar los secretos <font name="Courier">VERCEL_TOKEN</font>, <font name="Courier">VERCEL_ORG_ID</font> y <font name="Courier">VERCEL_PROJECT_ID</font>.'),
 P('El despliegue productivo se ejecuta solamente en push a <font name="Courier">main</font> y después de que <font name="Courier">verify</font> finaliza correctamente. La mejora visible incluida en el commit <b>760df94</b> es el aviso “Control QR activo: un código solo permite un ingreso”.'),
 P('6. Secuencia para el video (3-5 minutos)', 'H'),
 P('1) Mostrar la URL pública antes del cambio. 2) Mostrar el aviso de mejora local. 3) Ejecutar <font name="Courier">git show --stat --oneline 760df94</font>. 4) Hacer <font name="Courier">git push origin main</font>. 5) Abrir Actions y seguir el mismo commit en pruebas, build y deploy. 6) Recargar Vercel, mostrar el aviso y guardar un evento/entrada ficticios. 7) Mostrar el dato en Supabase.'),
 P('7. Lista de evidencias pendientes', 'H'),
 Table([[P('<b>Elemento</b>', 'Small'), P('<b>Estado</b>', 'Small'), P('<b>Qué debe añadirse</b>', 'Small')],
        [P('Repositorio y commit', 'Small'), P('Preparado', 'Small'), P('URL del fork/repositorio y captura del commit 760df94', 'Small')],
        [P('Pruebas/build', 'Small'), P('Preparado', 'Small'), P('Captura de Actions en verde', 'Small')],
        [P('Supabase', 'Small'), P('Pendiente', 'Small'), P('Capturas de API y tablas con el mismo dato', 'Small')],
        [P('Docker', 'Small'), P('Pendiente', 'Small'), P('Capturas de build, ejecución y reinicio', 'Small')],
        [P('Vercel', 'Small'), P('Pendiente', 'Small'), P('URL pública y captura del despliegue', 'Small')],
        [P('Video', 'Small'), P('Pendiente', 'Small'), P('Enlace accesible, no listado o Drive', 'Small')]], colWidths=[4.2*cm, 3*cm, 9*cm]),
 PageBreak()]

story += [P('Anexo. Comandos de entrega', 'H'),
 P('<font name="Courier">git remote -v<br/>git switch -c main<br/>git push -u origin main</font>'),
 P('No incluir archivos <font name="Courier">.env.local</font>, claves, contraseñas ni datos reales en el repositorio, capturas o video. El PDF final debe mantenerse por debajo de 10 MB y contener los enlaces accesibles solicitados por la consigna.'),
 P('Nota de transparencia: este borrador contiene la implementación y las evidencias locales disponibles. Las pruebas contra tu proyecto Supabase, el daemon Docker, Vercel y el video requieren tus cuentas/entorno y deben completarse siguiendo los pasos anteriores.', 'Box')]

doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(OUT)
