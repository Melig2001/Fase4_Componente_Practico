# -*- coding: utf-8 -*-
"""
========================================================================
Fase 4: Practicas simuladas
Ejercicio 1: Sistema Integral de Gestion de Clientes, Servicios y Reservas
Empresa: Software FJ
Curso: Programacion (213023) - UNAD
========================================================================

Sistema orientado a objetos SIN base de datos. Toda la informacion se
guarda en objetos y listas en memoria; los archivos solo se usan para el
REGISTRO DE EVENTOS Y ERRORES (archivo de logs).

Conceptos aplicados:
  * ABSTRACCION   -> Clases abstractas EntidadBase y Servicio (ABC).
  * HERENCIA      -> ReservaSala, AlquilerEquipo y AsesoriaEspecializada
                     heredan de Servicio.
  * POLIMORFISMO  -> calcular_costo() y describir() se sobrescriben.
  * ENCAPSULACION -> Cliente protege sus datos con atributos privados
                     y propiedades (getters/setters con validacion).
  * SOBRECARGA    -> calcular_costo() acepta parametros opcionales
                     (impuestos, descuento).
  * EXCEPCIONES   -> Excepciones personalizadas + try/except,
                     try/except/else, try/except/finally y
                     encadenamiento (raise ... from ...).

Autor: Gisell Melissa Gómez Pineda
Grupo: 11
========================================================================
"""

import logging
from abc import ABC, abstractmethod
from datetime import datetime


# ========================================================================
# 1. CONFIGURACION DEL ARCHIVO DE LOGS
# ========================================================================
# Cada evento o error se escribira en "sistema_logs.log" sin detener el
# programa. Tambien se muestra por consola para seguir la ejecucion.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler("sistema_logs.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("SoftwareFJ")


# ========================================================================
# 2. EXCEPCIONES PERSONALIZADAS
# ========================================================================
class ErrorSistema(Exception):
    """Excepcion base del sistema. Todas las demas heredan de ella."""
    pass


class DatosInvalidosError(ErrorSistema):
    """Se lanza cuando los datos de un cliente o servicio no son validos."""
    pass


class ServicioNoDisponibleError(ErrorSistema):
    """Se lanza cuando se intenta usar un servicio que no esta disponible."""
    pass


class ReservaInvalidaError(ErrorSistema):
    """Se lanza cuando una reserva no cumple las reglas de negocio."""
    pass


# ========================================================================
# 3. CLASE ABSTRACTA BASE (ABSTRACCION)
# ========================================================================
class EntidadBase(ABC):
    """Representa cualquier entidad general del sistema.

    Es abstracta: obliga a las subclases a implementar resumen().
    """

    def __init__(self, identificador):
        self.identificador = identificador

    @abstractmethod
    def resumen(self):
        """Devuelve una descripcion corta de la entidad."""
        raise NotImplementedError


# ========================================================================
# 4. CLASE CLIENTE (ENCAPSULACION + VALIDACIONES)
# ========================================================================
class Cliente(EntidadBase):
    """Cliente de la empresa con datos personales encapsulados."""

    def __init__(self, identificador, nombre, correo, telefono):
        super().__init__(identificador)
        # Atributos privados (encapsulacion): se accede via propiedades
        self._nombre = None
        self._correo = None
        self._telefono = None
        # Usamos los setters para validar desde la creacion
        self.nombre = nombre
        self.correo = correo
        self.telefono = telefono

    # --- Propiedad NOMBRE con validacion ---
    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        if not valor or not str(valor).strip():
            raise DatosInvalidosError("El nombre del cliente no puede estar vacio.")
        self._nombre = str(valor).strip()

    # --- Propiedad CORREO con validacion ---
    @property
    def correo(self):
        return self._correo

    @correo.setter
    def correo(self, valor):
        if not valor or "@" not in str(valor) or "." not in str(valor):
            raise DatosInvalidosError(f"Correo invalido: '{valor}'.")
        self._correo = str(valor).strip()

    # --- Propiedad TELEFONO con validacion ---
    @property
    def telefono(self):
        return self._telefono

    @telefono.setter
    def telefono(self, valor):
        digitos = str(valor).strip()
        if not digitos.isdigit() or len(digitos) < 7:
            raise DatosInvalidosError(f"Telefono invalido: '{valor}'.")
        self._telefono = digitos

    def resumen(self):
        return f"Cliente #{self.identificador}: {self.nombre} ({self.correo})"


# ========================================================================
# 5. CLASE ABSTRACTA SERVICIO (ABSTRACCION + POLIMORFISMO)
# ========================================================================
class Servicio(EntidadBase):
    """Servicio generico. Cada servicio concreto define su costo."""

    def __init__(self, identificador, nombre, tarifa_base, disponible=True):
        super().__init__(identificador)
        if tarifa_base < 0:
            raise DatosInvalidosError("La tarifa base no puede ser negativa.")
        self.nombre = nombre
        self.tarifa_base = tarifa_base
        self.disponible = disponible

    def resumen(self):
        """Implementacion del metodo abstracto heredado de EntidadBase."""
        estado = "disponible" if self.disponible else "no disponible"
        return f"Servicio #{self.identificador}: {self.nombre} ({estado})"

    @abstractmethod
    def describir(self):
        """Descripcion propia de cada tipo de servicio."""
        raise NotImplementedError

    @abstractmethod
    def _costo_por_duracion(self, duracion):
        """Costo bruto segun la duracion (lo define cada subclase)."""
        raise NotImplementedError

    # --- SOBRECARGA simulada: parametros opcionales ---
    def calcular_costo(self, duracion, impuestos=False, descuento=0):
        """Calcula el costo del servicio.

        Variantes soportadas (sobrecarga simulada):
          calcular_costo(duracion)
          calcular_costo(duracion, impuestos=True)
          calcular_costo(duracion, impuestos=True, descuento=10)
        """
        if duracion <= 0:
            raise DatosInvalidosError("La duracion debe ser mayor que cero.")

        costo = self._costo_por_duracion(duracion)          # polimorfismo

        if descuento:
            if descuento < 0 or descuento > 100:
                raise DatosInvalidosError("Descuento fuera de rango (0-100).")
            costo -= costo * (descuento / 100)

        if impuestos:
            costo += costo * 0.19                            # IVA 19%

        return round(costo, 2)


# --- Servicios especializados (HERENCIA + POLIMORFISMO) -----------------
class ReservaSala(Servicio):
    """Reserva de salas. Se cobra por hora."""

    def describir(self):
        return f"Reserva de sala '{self.nombre}' (${self.tarifa_base:,.0f}/hora)"

    def _costo_por_duracion(self, duracion):
        return self.tarifa_base * duracion   # duracion en horas


class AlquilerEquipo(Servicio):
    """Alquiler de equipos. Se cobra por dia con recargo fijo de seguro."""

    SEGURO = 20_000

    def describir(self):
        return f"Alquiler de equipo '{self.nombre}' (${self.tarifa_base:,.0f}/dia)"

    def _costo_por_duracion(self, duracion):
        return self.tarifa_base * duracion + self.SEGURO   # duracion en dias


class AsesoriaEspecializada(Servicio):
    """Asesoria especializada. Se cobra por hora con tarifa premium."""

    def describir(self):
        return f"Asesoria especializada '{self.nombre}' (${self.tarifa_base:,.0f}/hora)"

    def _costo_por_duracion(self, duracion):
        # Despues de 3 horas se aplica una tarifa premium (1.5x) a las extra
        if duracion <= 3:
            return self.tarifa_base * duracion
        base = self.tarifa_base * 3
        extra = self.tarifa_base * 1.5 * (duracion - 3)
        return base + extra


# ========================================================================
# 6. CLASE RESERVA
# ========================================================================
class Reserva(EntidadBase):
    """Integra un cliente, un servicio, la duracion y el estado."""

    def __init__(self, identificador, cliente, servicio, duracion):
        super().__init__(identificador)
        if not isinstance(cliente, Cliente):
            raise ReservaInvalidaError("La reserva requiere un Cliente valido.")
        if not isinstance(servicio, Servicio):
            raise ReservaInvalidaError("La reserva requiere un Servicio valido.")

        self.cliente = cliente
        self.servicio = servicio
        self.duracion = duracion
        self.estado = "pendiente"
        self.costo_total = 0.0

    def confirmar(self, impuestos=True, descuento=0):
        """Confirma la reserva calculando su costo. Usa try/except/else."""
        try:
            if not self.servicio.disponible:
                raise ServicioNoDisponibleError(
                    f"El servicio '{self.servicio.nombre}' no esta disponible.")
            costo = self.servicio.calcular_costo(self.duracion, impuestos, descuento)
        except ErrorSistema as e:
            # Encadenamiento de excepciones: conservamos la causa original
            self.estado = "rechazada"
            logger.error(f"Reserva #{self.identificador} rechazada: {e}")
            raise ReservaInvalidaError(
                f"No se pudo confirmar la reserva #{self.identificador}") from e
        else:
            # Solo si NO hubo excepcion
            self.costo_total = costo
            self.estado = "confirmada"
            logger.info(
                f"Reserva #{self.identificador} confirmada. "
                f"Cliente: {self.cliente.nombre} | {self.servicio.describir()} | "
                f"Total: ${costo:,.2f}")
            return costo

    def cancelar(self):
        """Cancela la reserva."""
        self.estado = "cancelada"
        logger.info(f"Reserva #{self.identificador} cancelada.")

    def resumen(self):
        return (f"Reserva #{self.identificador} [{self.estado}] - "
                f"{self.cliente.nombre} -> {self.servicio.nombre} "
                f"({self.duracion}) = ${self.costo_total:,.2f}")


# ========================================================================
# 7. GESTOR CENTRAL DEL SISTEMA
# ========================================================================
class SistemaGestion:
    """Administra las listas internas de clientes, servicios y reservas."""

    def __init__(self):
        self.clientes = []
        self.servicios = []
        self.reservas = []

    def registrar_cliente(self, *args):
        """Crea y registra un cliente. Maneja errores sin caer el sistema."""
        try:
            cliente = Cliente(*args)
        except DatosInvalidosError as e:
            logger.error(f"Fallo al registrar cliente: {e}")
            return None
        else:
            self.clientes.append(cliente)
            logger.info(f"Cliente registrado: {cliente.resumen()}")
            return cliente

    def registrar_servicio(self, servicio):
        """Registra un servicio ya creado."""
        self.servicios.append(servicio)
        logger.info(f"Servicio registrado: {servicio.describir()}")
        return servicio

    def crear_reserva(self, identificador, cliente, servicio, duracion,
                      impuestos=True, descuento=0):
        """Crea y confirma una reserva usando try/except/finally."""
        reserva = None
        try:
            reserva = Reserva(identificador, cliente, servicio, duracion)
            reserva.confirmar(impuestos, descuento)
        except ErrorSistema as e:
            logger.warning(f"Reserva #{identificador} no completada: {e}")
        finally:
            # El finally SIEMPRE se ejecuta: garantiza el registro
            if reserva is not None:
                self.reservas.append(reserva)
            logger.info(f"Fin del intento de reserva #{identificador}.")
        return reserva

    def reporte(self):
        """Imprime un reporte final del estado del sistema."""
        print("\n" + "=" * 60)
        print("REPORTE FINAL DEL SISTEMA")
        print("=" * 60)
        print(f"Clientes registrados: {len(self.clientes)}")
        print(f"Servicios registrados: {len(self.servicios)}")
        print(f"Reservas procesadas:  {len(self.reservas)}")
        print("-" * 60)
        for r in self.reservas:
            print("  " + r.resumen())
        print("=" * 60)


# ========================================================================
# 8. SIMULACION DE AL MENOS 10 OPERACIONES (validas e invalidas)
# ========================================================================
def main():
    logger.info("===== INICIO DE LA SIMULACION - Software FJ =====")
    sistema = SistemaGestion()

    # ---- Operaciones sobre CLIENTES (validas e invalidas) ----
    c1 = sistema.registrar_cliente(1, "Ana Gomez", "ana@correo.com", "3001234567")   # 1 valida
    c2 = sistema.registrar_cliente(2, "Luis Rojas", "luis@correo.com", "3009876543")  # 2 valida
    sistema.registrar_cliente(3, "", "malo@correo.com", "3001112222")                 # 3 INVALIDA (nombre)
    sistema.registrar_cliente(4, "Pedro Diaz", "correo-malo", "3005556666")           # 4 INVALIDA (correo)
    sistema.registrar_cliente(5, "Sara Ruiz", "sara@correo.com", "123")               # 5 INVALIDA (telefono)

    # ---- Operaciones sobre SERVICIOS ----
    sala = ReservaSala(101, "Sala Norte", 50_000)
    equipo = AlquilerEquipo(102, "Proyector 4K", 30_000)
    asesoria = AsesoriaEspecializada(103, "Consultoria TI", 120_000)
    asesoria_off = AsesoriaEspecializada(104, "Auditoria", 150_000, disponible=False)

    sistema.registrar_servicio(sala)        # 6
    sistema.registrar_servicio(equipo)      # 7
    sistema.registrar_servicio(asesoria)    # 8
    sistema.registrar_servicio(asesoria_off)  # servicio no disponible

    # ---- Operaciones sobre RESERVAS (exitosas y fallidas) ----
    sistema.crear_reserva(1001, c1, sala, duracion=4, impuestos=True)                 # 9 exitosa
    sistema.crear_reserva(1002, c2, equipo, duracion=3, descuento=10)                 # 10 exitosa
    sistema.crear_reserva(1003, c1, asesoria, duracion=5, impuestos=True)             # 11 exitosa (tarifa premium)
    sistema.crear_reserva(1004, c2, asesoria_off, duracion=2)                         # 12 FALLIDA (no disponible)
    sistema.crear_reserva(1005, c1, sala, duracion=-1)                                # 13 FALLIDA (duracion invalida)

    # Reporte final
    sistema.reporte()
    logger.info("===== FIN DE LA SIMULACION =====")
    print("\nRevisa el archivo 'sistema_logs.log' para ver el registro completo.")


if __name__ == "__main__":
    main()
