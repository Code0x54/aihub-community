# AI Hub Community · Español

**Por ahora solo se ofrece el código fuente. El instalador de Windows aún no se ha publicado.** [**Empezar con el código fuente**](../QUICKSTART.es.md)

SHA256SUMS solo corresponde al EXE independiente. Verifica el ZIP del código fuente con la suma de comprobación que se proporciona por separado junto al archivo.

[English](en.md) · [한국어](ko.md) · [日本語](ja.md) · [简体中文](zh-CN.md) · [Deutsch](de.md) · [Français](fr.md) · [Español](es.md) · [Português do Brasil](pt-BR.md)

## Descarga y requisitos

La primera versión se dirige a Windows 11 x64. Windows 10, Windows en ARM, macOS, Linux y otros sistemas siguen sin verificar. No se garantiza la compatibilidad. Solo se prevé asistencia técnica para Windows 11 x64.

### Vista previa del instalador de Windows (sin publicar)

`AIHub-Community.exe` · [EXE SHA-256](../SHA256SUMS) · ≥ 1 GiB · .NET Framework 4.8 · Edge / Chrome

Versión preliminar sin firma. Compruebe la suma de verificación antes de instalar.

## Instalación

Elija una carpeta local privada. No necesita permisos de administrador. Comprueba el SHA-256 antes de hacer doble clic. Usa la ruta propuesta o indica una carpeta nueva en un disco fijo. Python está incluido. Los accesos directos son opcionales.

**Menú Inicio** / **Acceso en el escritorio** → **Instalar o reparar** → **Abrir AI Hub** (`Start.exe`)

![Instalación](images/setup-es.png)

## Ejemplo de cinco minutos

**Abrir ejemplo** → **Revisión** → **Aprobar** / **Rechazar**

Lee la propuesta, indica el motivo y confirma. Revisa la decisión en la página de inicio. No hace falta una cuenta.

![Ejemplo · Preparar lanzamiento](images/home-es.png)

## Conexión con IA · MCP

Instala por separado el cliente que prefieras. Abre el perfil del proyecto y pide un resumen para retomar el trabajo. Crea perfiles exclusivos para este proyecto sin alterar los ajustes predeterminados.

**Conexiones de IA** → **Configurar ambas apps** → **Repetir diagnóstico** → **Abrir Codex** / **Abrir Claude Code**

La prueba local no inicia sesión. Las apps pueden enviar datos al proveedor y generar cargos.

## Copia de seguridad y recuperación

**Copias y restauración** → **Crear copia ahora** → **Restaurar en una copia**

Guarda registros, decisiones y revisiones. La restauración crea una copia y conserva el original. Comprueba que la copia esté activa y reinicia las sesiones con su perfil. Guarda otra copia en un lugar seguro en otro disco.

`MyHub/data` · `MyHub/recovered-*` · `MyHub/connections`

## Privacidad

Los datos se guardan en MyHub. No se envían estadísticas de uso. Revise qué comparte con su cliente de IA. La prueba local no inicia sesión. Las apps pueden enviar datos al proveedor y generar cargos.

## Preguntas frecuentes y solución de problemas

¿Funciona sin conexión? Sí. Si la instalación falla, cierra las sesiones, comprueba los permisos de escritura y vuelve a intentarlo en la misma ruta. Haz una copia antes de actualizar. Para desinstalar, abre el instalador de nuevo.

- **Instalar o reparar** — Compruebe los permisos de escritura y el espacio libre antes de reintentar. Conserve MyHub.
- **Recuperar la actualización interrumpida** — Se conservarán los datos y las copias de MyHub. Cierre AI Hub y las aplicaciones conectadas.
- **Desinstalar** — Aplicación eliminada. Los datos siguen en MyHub.

La primera versión se dirige a Windows 11 x64. Windows 10, Windows en ARM, macOS, Linux y otros sistemas siguen sin verificar. No se garantiza la compatibilidad. Solo se prevé asistencia técnica para Windows 11 x64.

## Notas de la versión · 0.2.3

Ocho idiomas, revisión local y versión preliminar del instalador de Windows.

La primera versión se dirige a Windows 11 x64. Windows 10, Windows en ARM, macOS, Linux y otros sistemas siguen sin verificar. No se garantiza la compatibilidad. Solo se prevé asistencia técnica para Windows 11 x64.

[Recuperación sin conexión de la versión instalada (en inglés)](../SUPPORT.md#windows-offline-recovery)

[Community / Pro](EDITIONS.md) · [CLI](../OPERATIONS.md)
