from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator, RegexValidator
from decimal import Decimal


# =========================================================
# Mixins y utilidades
# =========================================================

class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class ActiveFlagModel(models.Model):
    """Muchas tablas del DER incluyen is_active con default True."""
    is_active = models.BooleanField(default=True)

    class Meta:
        abstract = True


class LogicalDeleteModel(models.Model):
    """Borrado lógico genérico. Si tuvieras flags específicos como DELETE_Dir,
    podés mantenerlos; aquí estandarizamos a 'DELETE'.
    """
    DELETE = models.BooleanField(default=False)

    class Meta:
        abstract = True


phone_re = RegexValidator(
    regex=r"^\+?\d{7,20}$",
    message="Ingrese un teléfono válido (7-20 dígitos, opcional +)."
)


# =========================================================
# Personas (Pacientes y Profesionales) con vínculo 1:1 a User
# =========================================================

class Especialidad(TimeStampedModel, ActiveFlagModel):
    id_especialidad = models.BigAutoField(primary_key=True)
    nombre_espe = models.CharField(max_length=100)
    descripcion_espe = models.CharField(max_length=500, blank=True)

    def __str__(self):
        return self.nombre_espe


class Paciente(TimeStampedModel, ActiveFlagModel):
    id_paciente = models.BigAutoField(primary_key=True)
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="perfil_paciente")
    dni_paciente = models.IntegerField(unique=True)
    fecha_nacimiento = models.DateTimeField()
    telefono_paciente = models.CharField(max_length=50)
    direccion = models.CharField(max_length=255, blank=True)
    ciudad = models.CharField(max_length=100, blank=True)
    provincia = models.CharField(max_length=100, blank=True)
    contacto_emergencia = models.CharField(max_length=100)
    notas_paciente = models.CharField(max_length=400, blank=True)

    def __str__(self):
        return f"Paciente {self.user.get_full_name() or self.user.username}"


class Profesional(TimeStampedModel, ActiveFlagModel):
    id_profesional = models.BigAutoField(primary_key=True)
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="perfil_profesional")
    especialidad = models.ForeignKey(Especialidad, on_delete=models.PROTECT)
    telefono_profes = models.CharField(max_length=50)
    matricula_profes = models.IntegerField()
    horario_atencion = models.JSONField(blank=True, null=True, help_text="Ej: {'lunes': ['09:00-12:00', '14:00-18:00']}")

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.especialidad})"


# =========================================================
# Coberturas y relación Paciente-Cobertura
# =========================================================

class Cobertura(TimeStampedModel, ActiveFlagModel):
    id_cobertura = models.BigAutoField(primary_key=True)
    nombre_cobertura = models.CharField(max_length=200)
    tipo_cobertura = models.CharField(max_length=100)
    cuit_cobertura = models.CharField(max_length=20)
    reglas_facturacion = models.JSONField()

    def __str__(self):
        return self.nombre_cobertura


class PacienteCobertura(TimeStampedModel, ActiveFlagModel):
    id_paciente_cobertura = models.BigAutoField(primary_key=True)
    paciente = models.ForeignKey(Paciente, on_delete=models.CASCADE, related_name="coberturas")
    cobertura = models.ForeignKey(Cobertura, on_delete=models.CASCADE, related_name="afiliados")
    numero_afiliado = models.BigIntegerField()
    vigente_desde = models.DateField()
    vigente_hasta = models.DateField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["paciente", "cobertura", "numero_afiliado"], name="uniq_afiliado_paciente_cobertura")
        ]


# =========================================================
# Consultorios y estados/turnos
# =========================================================

class EstadoTurno(TimeStampedModel, ActiveFlagModel):
    id_estado_turno = models.BigAutoField(primary_key=True)
    nombre_est_tur = models.CharField(max_length=200)
    descripcion_est_tur = models.CharField(max_length=300, blank=True)
    orden_est_tur = models.BigIntegerField()

    def __str__(self):
        return self.nombre_est_tur


class Consultorio(TimeStampedModel, ActiveFlagModel):
    id_consultorio = models.BigAutoField(primary_key=True)
    nombre_consul = models.CharField(max_length=200)
    ubicacion_consul = models.CharField(max_length=255, blank=True)
    capacidad_consul = models.IntegerField()

    def __str__(self):
        return self.nombre_consul


class Turno(TimeStampedModel, ActiveFlagModel, LogicalDeleteModel):
    id_turno = models.BigAutoField(primary_key=True)
    paciente = models.ForeignKey(Paciente, on_delete=models.PROTECT, related_name="turnos")
    profesional = models.ForeignKey(Profesional, on_delete=models.PROTECT, related_name="turnos")
    consultorio = models.ForeignKey(Consultorio, on_delete=models.PROTECT, related_name="turnos")
    estado_turno = models.ForeignKey(EstadoTurno, on_delete=models.PROTECT, related_name="turnos")
    fecha_turno = models.DateField()
    hora_inicio_turno = models.TimeField()
    hora_fin_turno = models.TimeField()
    motivo_turno = models.CharField(max_length=1000, blank=True)
    canal_preferido_notif = models.BooleanField(default=False)
    observaciones_turno = models.CharField(max_length=2000, blank=True)

    class Meta:
        indexes = [models.Index(fields=["fecha_turno", "hora_inicio_turno", "profesional"])]


# =========================================================
# Notificaciones
# =========================================================

class TipoNotificacion(TimeStampedModel, ActiveFlagModel):
    id_tipo_notif = models.BigAutoField(primary_key=True)
    nombre_tip_notif = models.CharField(max_length=30)
    descripcion_tip_notif = models.CharField(max_length=300, blank=True)

    def __str__(self):
        return self.nombre_tip_notif


class Notificacion(TimeStampedModel, ActiveFlagModel):
    id_notificacion = models.BigAutoField(primary_key=True)
    turno = models.ForeignKey(Turno, on_delete=models.CASCADE, related_name="notificaciones")
    tipo_notificacion = models.ForeignKey(TipoNotificacion, on_delete=models.PROTECT)
    paciente = models.ForeignKey(Paciente, on_delete=models.PROTECT, related_name="notificaciones")
    asunto_notif = models.CharField(max_length=200, blank=True)
    cuerpo_notif = models.CharField(max_length=2000, blank=True)

    def __str__(self):
        return f"{self.tipo_notificacion} → {self.paciente}"


# =========================================================
# Sesiones (tipos y sesiones)
# =========================================================

class TipoSesion(TimeStampedModel, ActiveFlagModel):
    id_tipo_sesion = models.BigAutoField(primary_key=True)
    nombre_tip_ses = models.CharField(max_length=200)
    descripcion_tip_ses = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return self.nombre_tip_ses


class Sesion(TimeStampedModel, ActiveFlagModel):
    id_sesion = models.BigAutoField(primary_key=True)
    turno = models.ForeignKey(Turno, on_delete=models.PROTECT, related_name="sesiones")
    tipo_sesion = models.ForeignKey(TipoSesion, on_delete=models.PROTECT)
    duracion_min_ses = models.IntegerField(validators=[MinValueValidator(0)], null=True, blank=True)
    realizada_ses = models.BooleanField(default=False)
    notas_clinicas_resumen = models.CharField(max_length=2000, blank=True)

    def __str__(self):
        return f"Sesión #{self.id_sesion} - {self.tipo_sesion}"


# =========================================================
# Asistencias (estados y registros)
# =========================================================

class EstadoAsistencia(TimeStampedModel, ActiveFlagModel):
    id_estado_asistencia = models.BigAutoField(primary_key=True)
    nombre_est_asis = models.CharField(max_length=200)
    descripcion_est_asis = models.CharField(max_length=300, blank=True)

    def __str__(self):
        return self.nombre_est_asis


class Asistencia(TimeStampedModel, ActiveFlagModel):
    id_asistencia = models.BigAutoField(primary_key=True)
    turno = models.ForeignKey(Turno, on_delete=models.CASCADE, related_name="asistencias", null=True, blank=True)
    estado_asistencia = models.ForeignKey(EstadoAsistencia, on_delete=models.PROTECT)
    timestamp_marcacion = models.DateTimeField()
    observaciones_asis = models.CharField(max_length=2000, blank=True)

    def __str__(self):
        return f"Asistencia #{self.id_asistencia} - {self.estado_asistencia}"


# =========================================================
# Formularios / Entrevistas
# =========================================================

class Formulario(TimeStampedModel, ActiveFlagModel):
    id_formulario = models.BigAutoField(primary_key=True)
    nombre_form = models.CharField(max_length=200)
    proposito_admi_form = models.CharField(max_length=300, blank=True)
    version_form = models.IntegerField(default=1)

    def __str__(self):
        return self.nombre_form


class Pregunta(TimeStampedModel, ActiveFlagModel):
    id_pregunta = models.BigAutoField(primary_key=True)
    formulario = models.ForeignKey(Formulario, on_delete=models.CASCADE, related_name="preguntas")
    texto_preg = models.CharField(max_length=500)
    tipo_preg = models.IntegerField()
    requerido_preg = models.BooleanField(default=False)
    orden_preg = models.IntegerField(default=1)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["formulario", "orden_preg"], name="uniq_pregunta_orden_por_formulario")
        ]

    def __str__(self):
        return self.texto_preg


class Opcion(TimeStampedModel, ActiveFlagModel):
    id_opcion = models.BigAutoField(primary_key=True)
    pregunta = models.ForeignKey(Pregunta, on_delete=models.CASCADE, related_name="opciones")
    etiqueta_opt = models.CharField(max_length=300)
    valor_opt = models.IntegerField()

    def __str__(self):
        return self.etiqueta_opt


class RespuestaEntrevista(TimeStampedModel, ActiveFlagModel):
    id_respuesta = models.BigAutoField(primary_key=True)
    paciente = models.ForeignKey(Paciente, on_delete=models.CASCADE, related_name="respuestas_entrevista")
    pregunta = models.ForeignKey(Pregunta, on_delete=models.CASCADE, related_name="respuestas")
    opcion = models.ForeignKey(Opcion, on_delete=models.SET_NULL, null=True, blank=True)
    valor_texto_resp = models.CharField(max_length=3000, blank=True)
    valor_numero_resp = models.BigIntegerField(null=True, blank=True)
    valor_fecha_resp = models.DateField(null=True, blank=True)
    fecha_resp = models.DateField()

    class Meta:
        indexes = [models.Index(fields=["paciente", "pregunta", "fecha_resp"])]


# =========================================================
# Historias clínicas, observaciones, planes, informes
# =========================================================

class HistoriaClinicaInicial(TimeStampedModel, ActiveFlagModel):
    id_historia_inicial = models.BigAutoField(primary_key=True)
    paciente = models.ForeignKey(Paciente, on_delete=models.CASCADE, related_name="historias_iniciales")
    resumen_his_clin = models.CharField(max_length=5000, blank=True)
    fecha_cierre_hist_clin = models.DateField(null=True, blank=True)
    url_pdf_his_clin = models.CharField(max_length=200, blank=True)
    firmado_his_clin = models.BooleanField(default=False)

    def __str__(self):
        return f"Historia inicial #{self.id_historia_inicial} de {self.paciente}"


class Observacion(TimeStampedModel, ActiveFlagModel):
    id_observacion = models.BigAutoField(primary_key=True)
    profesional = models.ForeignKey(Profesional, on_delete=models.PROTECT, related_name="observaciones")
    sesion = models.ForeignKey(Sesion, on_delete=models.SET_NULL, null=True, blank=True, related_name="observaciones")
    fecha_obs = models.DateField()
    es_publica = models.BooleanField(default=False)
    tipo_obs = models.CharField(max_length=300, blank=True)
    titulo_obs = models.CharField(max_length=300, blank=True)
    contenido_obs = models.CharField(max_length=10000, blank=True)

    def __str__(self):
        return self.titulo_obs or f"Obs #{self.id_observacion}"


class PlanTerapeutico(TimeStampedModel, ActiveFlagModel):
    id_plan = models.BigAutoField(primary_key=True)
    paciente = models.ForeignKey(Paciente, on_delete=models.CASCADE, related_name="planes")
    profesional = models.ForeignKey(Profesional, on_delete=models.PROTECT, related_name="planes_creados")
    objetivo_general = models.CharField(max_length=10000, blank=True)
    objetivo_especificos = models.CharField(max_length=10000, blank=True)
    fecha_inicio_plan = models.DateField()
    fecha_revision_plan = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"Plan #{self.id_plan} - {self.paciente}"


class EstadoInforme(TimeStampedModel, ActiveFlagModel):
    id_estado_informe = models.BigAutoField(primary_key=True)
    nombre_est_inf = models.CharField(max_length=200)
    descripcion_est_inf = models.CharField(max_length=300, blank=True)

    def __str__(self):
        return self.nombre_est_inf


class Informe(TimeStampedModel, ActiveFlagModel):
    id_informe = models.BigAutoField(primary_key=True)
    paciente = models.ForeignKey(Paciente, on_delete=models.CASCADE, related_name="informes")
    estado_informe = models.ForeignKey(EstadoInforme, on_delete=models.PROTECT)
    titulo_infor = models.CharField(max_length=100)
    descripcion_infor = models.CharField(max_length=1000, blank=True)
    version_actual_infor = models.IntegerField(default=1)
    url_pdf_firmado_infor = models.CharField(max_length=200, blank=True)
    fecha_emision_infor = models.DateField(null=True, blank=True)

    def __str__(self):
        return self.titulo_infor


class VersionInforme(TimeStampedModel, ActiveFlagModel):
    id_informe_version = models.BigAutoField(primary_key=True)
    informe = models.ForeignKey(Informe, on_delete=models.CASCADE, related_name="versiones")
    nro_version = models.IntegerField(default=1)
    congelado = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["informe", "nro_version"], name="uniq_version_por_informe")
        ]

    def __str__(self):
        return f"{self.informe} v{self.nro_version}"


class ParticipacionInforme(TimeStampedModel, ActiveFlagModel):
    id_informe_part = models.BigAutoField(primary_key=True)
    profesional = models.ForeignKey(Profesional, on_delete=models.PROTECT, related_name="participaciones_informes")
    informe = models.ForeignKey(Informe, on_delete=models.CASCADE, related_name="participaciones")
    rol_inf_part = models.CharField(max_length=200, blank=True)      # ej: autor, revisor
    seccion_aportada = models.CharField(max_length=200, blank=True)
    fecha_inf_part = models.DateField(null=True, blank=True)


# =========================================================
# Comprobantes, métodos de pago y pagos
# =========================================================

class TipoComprobante(TimeStampedModel):
    id_tipo_comp = models.BigAutoField(primary_key=True)
    nombre_tipo_comp = models.CharField(max_length=200)
    descripcion_tipo_comp = models.CharField(max_length=300, blank=True)

    def __str__(self):
        return self.nombre_tipo_comp


class EstadoComprobante(TimeStampedModel):
    id_estado_comp = models.BigAutoField(primary_key=True)
    nombre_estado_comp = models.CharField(max_length=200)
    descripcion_estado_comp = models.CharField(max_length=300, blank=True)

    def __str__(self):
        return self.nombre_estado_comp


class MetodoPago(TimeStampedModel):
    id_medio_pago = models.BigAutoField(primary_key=True)
    nombre_medio_pago = models.CharField(max_length=200)

    def __str__(self):
        return self.nombre_medio_pago


class Comprobante(TimeStampedModel):
    id_comprobante = models.BigAutoField(primary_key=True)
    sesion = models.ForeignKey(Sesion, on_delete=models.PROTECT, related_name="comprobantes")
    paciente = models.ForeignKey(Paciente, on_delete=models.PROTECT, related_name="comprobantes")
    cobertura = models.ForeignKey(Cobertura, on_delete=models.PROTECT, related_name="comprobantes")
    tipo_comp = models.ForeignKey(TipoComprobante, on_delete=models.PROTECT)
    estado_comp = models.ForeignKey(EstadoComprobante, on_delete=models.PROTECT)
    profesional = models.ForeignKey(Profesional, on_delete=models.PROTECT, related_name="comprobantes")
    concepto_comp = models.CharField(max_length=500, blank=True)
    importe_total_comp = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0'))])
    fecha_emision_comp = models.DateField()
    observaciones_comp = models.CharField(max_length=300, blank=True)

    def __str__(self):
        return f"Comp #{self.id_comprobante} - {self.paciente}"


class Pago(TimeStampedModel):
    id_pago = models.BigAutoField(primary_key=True)
    medio_pago = models.ForeignKey(MetodoPago, on_delete=models.PROTECT, related_name="pagos")
    comprobante = models.ForeignKey(Comprobante, on_delete=models.CASCADE, related_name="pagos")
    importe_pago = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0'))])
    fecha_pago = models.DateTimeField()
    observaciones_pago = models.CharField(max_length=500, blank=True)

    def __str__(self):
        return f"Pago {self.medio_pago} {self.importe_pago}"


# =========================================================
# Testimonios, FAQs e interacciones del asistente
# =========================================================

class Testimonio(TimeStampedModel, ActiveFlagModel):
    id_testimonio = models.BigAutoField(primary_key=True)
    paciente = models.ForeignKey(Paciente, on_delete=models.PROTECT, related_name="testimonios")
    email_contacto_test = models.EmailField()
    titulo_test = models.CharField(max_length=150)
    cuerpo_test = models.CharField(max_length=2000)
    fecha_envio = models.DateField()
    estado_publicacion = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.titulo_test


class FAQ(TimeStampedModel, ActiveFlagModel):
    id_faq = models.BigAutoField(primary_key=True)
    pregunta_faq = models.CharField(max_length=500)
    respuesta_faq = models.TextField()

    def __str__(self):
        return self.pregunta_faq


class InteraccionAsistente(TimeStampedModel, ActiveFlagModel):
    id_interaccion = models.BigAutoField(primary_key=True)
    faq = models.ForeignKey(FAQ, on_delete=models.SET_NULL, null=True, blank=True, related_name="interacciones")
    fecha_interaccion = models.DateTimeField()

    def __str__(self):
        return f"Interacción #{self.id_interaccion}"


# =========================================================
# Auditoría y seguridad (sugeridas)
# =========================================================

class AuditLog(models.Model):
    """Registro de auditoría genérico. Guardá entradas desde signals (post_save/post_delete)
    o desde tus servicios. 'changes' puede guardar un diff.
    """
    id_audit = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="auditorias")
    table = models.CharField(max_length=200)
    object_id = models.CharField(max_length=100)
    action = models.CharField(max_length=20)  # CREATED / UPDATED / DELETED / LOGIN / LOGOUT / EXPORT / PRINT
    timestamp = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=400, blank=True)
    changes = models.JSONField(null=True, blank=True)  # {field: [old, new]}

    class Meta:
        indexes = [models.Index(fields=["table", "object_id", "timestamp"])]


class AccessLog(models.Model):
    """Accesos de usuarios a áreas sensibles (HCE, informes firmados, etc.)."""
    id_access = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="accesos")
    recurso = models.CharField(max_length=200)  # ej: /informes/123/pdf
    descripcion = models.CharField(max_length=500, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        indexes = [models.Index(fields=["recurso", "timestamp"])]


class DataExportLog(models.Model):
    """Trazabilidad de exportaciones de datos (CSV/PDF/ZIP)."""
    id_export = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="exports")
    tipo = models.CharField(max_length=50)  # CSV / PDF / XLSX / ZIP
    destino = models.CharField(max_length=200, blank=True)  # email, ruta, etc.
    resultado = models.CharField(max_length=50, default="SUCCESS")  # SUCCESS / ERROR
    detalle = models.CharField(max_length=1000, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)


# =========================================================
# Señales sugeridas (comentadas): puedes activarlas en apps.py
# =========================================================
# from django.db.models.signals import post_save, post_delete
# from django.dispatch import receiver
#
# @receiver(post_save)
# def create_audit_on_save(sender, instance, created, **kwargs):
#     if sender in (AuditLog, AccessLog, DataExportLog):
#         return
#     try:
#         AuditLog.objects.create(
#             user=None,
#             table=sender._meta.label,
#             object_id=str(getattr(instance, instance._meta.pk.attname)),
#             action='CREATED' if created else 'UPDATED',
#         )
#     except Exception:
#         pass
#
# @receiver(post_delete)
# def create_audit_on_delete(sender, instance, **kwargs):
#     if sender in (AuditLog, AccessLog, DataExportLog):
#         return
#     try:
#         AuditLog.objects.create(
#             user=None,
#             table=sender._meta.label,
#             object_id=str(getattr(instance, instance._meta.pk.attname)),
#             action='DELETED',
#         )
#     except Exception:
#         pass
