import os
import webbrowser
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.checkbox import CheckBox
from kivy.uix.image import Image
from kivy.core.window import Window
from fpdf import FPDF
from datetime import datetime
import smtplib
from email.message import EmailMessage

Window.size = (360, 640)
LOGO_PATH = 'logo_bluetec.png'

class Informe(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        if os.path.exists(LOGO_PATH):
            self.add_widget(Image(source=LOGO_PATH, size_hint_y=None, height=100))

        self.scroll = ScrollView()
        self.form_layout = BoxLayout(orientation='vertical', size_hint_y=None, padding=10, spacing=10)
        self.form_layout.bind(minimum_height=self.form_layout.setter('height'))

        self.inputs = {}
        self.checkboxes = {}
        self.opciones_tecnicas = {}

        # Títulos iniciales
        self.add_label("Informe Técnico", 24, True)
        self.add_label("Comprobación de parámetros de Aire Acondicionado: Mantención Preventiva", 14)
        self.add_label("Lista de verificación de la inspección de mantenimiento preventivo del equipo de aire acondicionado.", 12)

        # Sección Preparado por / Ejecutado en
        self.add_input("Preparado por")
        self.add_input("Ejecutado en")

        # Datos generales
        self.add_label("Datos generales", 18, True)
        for campo in [
            "Fecha y hora de inicio",
            "Empresa/cliente",
            "Dirección",
            "Capacidad del equipo",
            "Tipo",
            "Marca",
            "Modelo",
            "Tipo de refrigerante",
            "Código o S/N"
        ]:
            self.add_input(campo)

        # Comprobación del aire acondicionado
        self.add_label("Comprobación del aire acondicionado", 18, True)
        self.add_input("Temperatura climatizada")
        self.add_input("Temperatura de set Point")

        # Control remoto
        self.add_label("Funcionamiento de control remoto con todas las funciones: Funciona excelente", 14)
        self.funciones = ["Encendido", "Apagado", "Frío", "Calor", "Deshumificador", "Fan"]
        for funcion in self.funciones:
            box = BoxLayout(size_hint_y=None, height=30)
            box.add_widget(Label(text=funcion))
            chk = CheckBox()
            box.add_widget(chk)
            self.checkboxes[funcion] = chk
            self.form_layout.add_widget(box)

        # Campos técnicos existentes
        campos_tecnicos = [
            "Estado físico de serpentin de condensador y evaporador",
            "Medición de presión en tubería de admisión",
            "Medición de presión en tubería de chequeo de capacidades de capacitores permanentes y arranque",
            "Limpieza de serpentines (Lavado y sopleteado)",
            "Limpieza de filtro de consola/manejadora interna/externa",
            "¿Chequeo de fajas?",
            "Chequeo de cojines y bushins de motores",
            "Chequeo de ventiladores"
        ]
        for campo in campos_tecnicos:
            self.add_input(campo)

        # Nuevos campos técnicos
        self.add_seleccion("Limpieza y chequeo de bomba de condensado (¿Se realiza?)")
        self.add_seleccion("Armado completo de equipo (Ejecutado)")

        # Campos después de "Prueba de velocidad de fan coil"
        nuevos_campos = [
            "Chequeo y ajuste de tornillería de sistema eléctrico y estructural",
            "Arrancar equipo",
            "Prueba de velocidad de fan coil",
            "Chequeo de set point en control remoto y unidad manejadora",
            "Arranca compresor",
            "Medición de tubería de admisión",
            "Medición de presión en tubería de descarga",
            "Chequeo de tubería de drenaje",
            "Complemento de refrigerante si fuera necesario",
            "Complemento y/o reemplazo de aislante térmico (armaflex y/o fibra)",
            "Revisa y ajusta el termostato",
            "Revise el serpentín del condensador para determinar si necesita ser limpiado",
            "Revise todos los cables y conexiones de los controles y las conexiones eléctricas",
            "Compruebe el desgaste del cinturón del soplador, tenselo y ajustelo",
            "Compruebe el voltaje y el amperaje de todos los motores con el medidor",
            "Revise el contactor del compresor",
            "Inspeccione visualmente el compresor y compruebe el consumo de energía",
            "Revise el condensador de arranque y el relé de potencial",
            "Revise el ajuste de corte del interruptor de presión",
            "Cambie el filtro de aire o limpie el filtro de tipo reutilizable",
            "Instala medidores y comprobar las presiones de funcionamiento",
            "Compruebe el nivel de refrigerante (freón) y avise si es necesario hacer ajustes",
            "Revise el drenaje de condensado y la bandeja y avise de cualquier discrepancia",
            "Compruebe la temperatura de la válvula de expansión y de la bobina",
            "Lubrique las piezas según sea necesario",
            "Revise el serpentín del evaporador y avise si está sucio o necesita limpiarlo"
        ]
        for campo in nuevos_campos:
            self.add_input(campo)

        # Sección Finalización
        self.add_label("Finalización", 18, True)
        for campo in ["Observaciones", "Comentario general / recomendaciones", "Encargado de área", "Técnico"]:
            self.add_input(campo)

        # Scroll y botones
        self.scroll.add_widget(self.form_layout)
        self.add_widget(self.scroll)

        btn_box = BoxLayout(size_hint_y=None, height=50)
        btn_preview = Button(text='Vista Previa')
        btn_send = Button(text='Enviar')
        btn_preview.bind(on_press=self.generar_pdf)
        btn_send.bind(on_press=self.popup_correo)
        btn_box.add_widget(btn_preview)
        btn_box.add_widget(btn_send)
        self.add_widget(btn_box)

    def add_label(self, text, font_size=14, bold=False):
        self.form_layout.add_widget(Label(text=text, size_hint_y=None, height=30, font_size=font_size))

    def add_input(self, label_text):
        self.form_layout.add_widget(Label(text=label_text, size_hint_y=None, height=25))
        ti = TextInput(size_hint_y=None, height=40)
        self.inputs[label_text] = ti
        self.form_layout.add_widget(ti)

    def add_seleccion(self, label_text):
        self.form_layout.add_widget(Label(text=label_text, size_hint_y=None, height=25))
        box = BoxLayout(size_hint_y=None, height=30)
        chk_ok = CheckBox()
        chk_na = CheckBox()
        self.opciones_tecnicas[label_text] = {'OK': chk_ok, 'N/A': chk_na}
        box.add_widget(Label(text="OK"))
        box.add_widget(chk_ok)
        box.add_widget(Label(text="N/A"))
        box.add_widget(chk_na)
        self.form_layout.add_widget(box)

    def generar_pdf(self, instance=None, nombre_archivo=None):
        datos = {campo: entrada.text for campo, entrada in self.inputs.items()}
        pdf = FPDF()
        pdf.add_page()
        if os.path.exists(LOGO_PATH):
            pdf.image(LOGO_PATH, x=10, y=8, w=33)
        pdf.set_font('Arial', 'B', 16)
        pdf.cell(0, 10, 'Informe Técnico', ln=True, align='C')
        pdf.set_font('Arial', '', 12)
        pdf.cell(0, 10, 'Comprobación de parámetros de Aire Acondicionado: Mantención Preventiva', ln=True, align='C')
        pdf.set_font('Arial', 'I', 10)
        pdf.cell(0, 10, 'Lista de verificación de la inspección de mantenimiento preventivo del equipo de aire acondicionado.', ln=True)
        pdf.ln(5)
        pdf.set_font('Arial', '', 11)
        for campo, valor in datos.items():
            pdf.multi_cell(0, 6, f"{campo}: {valor}")
        if not nombre_archivo:
            nombre_archivo = f"informe_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        pdf.output(nombre_archivo)
        webbrowser.open(nombre_archivo)
        return nombre_archivo

    def popup_correo(self, instance):
        box = BoxLayout(orientation='vertical', spacing=10, padding=10)
        correo_input = TextInput(hint_text="Correo del cliente", multiline=False)
        btn_enviar = Button(text="Enviar")
        box.add_widget(Label(text="Ingrese el correo del cliente:"))
        box.add_widget(correo_input)
        box.add_widget(btn_enviar)
        popup = Popup(title="Enviar informe", content=box, size_hint=(0.9, 0.5))
        btn_enviar.bind(on_press=lambda x: self.enviar_email(correo_input.text, popup))
        popup.open()

    def enviar_email(self, correo_destino, popup_ref):
        popup_ref.dismiss()
        nombre_archivo = f"informe_envio_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        self.generar_pdf(nombre_archivo=nombre_archivo)
        try:
            msg = EmailMessage()
            msg['Subject'] = 'Informe Técnico Bluetec'
            msg['From'] = 'jhoseph.suarez@gmail.com'
            msg['To'] = correo_destino
            msg.set_content('Adjunto informe técnico.')
            with open(nombre_archivo, 'rb') as f:
                msg.add_attachment(f.read(), maintype='application', subtype='pdf', filename=nombre_archivo)
            with smtplib.SMTP('smtp.gmail.com', 587) as smtp:
                smtp.starttls()
                smtp.login('jhoseph.suarez@gmail.com', 'hzrnaqbtlkfynjax')
                smtp.send_message(msg)
            Popup(title='Éxito', content=Label(text='Correo enviado correctamente'), size_hint=(0.8, 0.3)).open()
        except Exception as e:
            Popup(title='Error', content=Label(text=str(e)), size_hint=(0.8, 0.3)).open()

class MantenimientoApp(App):
    def build(self):
        return Informe()

if __name__ == '__main__':
    MantenimientoApp().run()
