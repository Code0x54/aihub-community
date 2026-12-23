# AI Hub Community · Español

[**Instalar con IA**](https://aihub.centurymin.com/es/#agent-install)

> Instala AI Hub Community en este equipo según https://aihub.centurymin.com/ai-install.md. Verifica la descarga y conserva mis datos y ajustes. Ayúdame a elegir un proyecto, conecta este cliente y comprueba la respuesta de traspaso del servidor MCP local.

[**Descargar para Windows · 0.3.1**](https://github.com/Code0x54/aihub-community/releases/download/v0.3.1/AIHub-Community.exe) · [**Empezar con el código fuente**](../QUICKSTART.es.md)

**0.3.1** · Abre AI Hub desde Inicio. Para quitarlo, ve a Configuración → Aplicaciones → Aplicaciones instaladas → AI Hub Community → Desinstalar. Los datos de MyHub se conservan por defecto.

A partir de la versión 0.2.7 para Windows, AI Hub se abre en su propia ventana. Pulsa × para salir. Cuando haya una actualización, puedes instalarla y reiniciar la aplicación al momento o dejarla para más tarde.

**[Abrir copias en la nube ↗](https://aihub.centurymin.com/billing/cloud)** · Consulta el último resumen en el móvil aunque el PC esté apagado. Community incluye un proyecto y Pro incluye diez.

En Web y móvil de la aplicación de Windows, selecciona las notas, las decisiones y el siguiente paso. Revisa el contenido, inicia sesión con Google e introduce el código de un solo uso en la aplicación para enviarlo. Usa la misma cuenta en el móvil.

Con 0.2.3 o 0.2.4, cierra AI Hub y actualiza una vez en la misma carpeta. Desde la versión 0.2.5, la aplicación de Windows busca actualizaciones firmadas en GitHub una vez al día al iniciarse. Abre Pro desde la aplicación y deja la pestaña abierta. Pro se abrirá automáticamente cuando se confirme el pago.

SHA256SUMS solo corresponde al EXE independiente. Verifica el ZIP del código fuente con la suma de comprobación que se proporciona por separado junto al archivo.

[English](en.md) · [한국어](ko.md) · [日本語](ja.md) · [简体中文](zh-CN.md) · [Deutsch](de.md) · [Français](fr.md) · [Español](es.md) · [Português do Brasil](pt-BR.md)

## Descarga y requisitos

La primera versión se dirige a Windows 11 x64. Windows 10, Windows en ARM, macOS, Linux y otros sistemas siguen sin verificar. No se garantiza la compatibilidad. Solo se prevé asistencia técnica para Windows 11 x64.

### Descargar para Windows

`AIHub-Community.exe` · [EXE SHA-256](../SHA256SUMS) · ≥ 1 GiB · .NET Framework 4.8 · Edge / Chrome

Versión preliminar sin firma. Compruebe la suma de verificación antes de instalar.

## Instalación

La instalación inicial requiere internet para descargar Python y sus dependencias de NuGet y PyPI. Después, Community funciona sin conexión ni cuenta. Elige una carpeta local privada. No necesitas permisos de administrador. Los accesos directos son opcionales.

**Instalar** → **Abrir AI Hub** → Nuevo proyecto → Primera nota → Conexiones de IA

Opciones de instalación · Examinar / Acceso en el escritorio · Omitir guía · Primeros pasos

![Instalación](images/setup-es.png)

## Ejemplo de cinco minutos

**Abrir ejemplo** → **Revisión** → **Aprobar** / **Rechazar**

Lee la propuesta, indica el motivo y confirma. Revisa la decisión en la página de inicio. No hace falta una cuenta.

![Ejemplo · Preparar lanzamiento](images/home-es.png)

## Conexión con IA · MCP

Instala por separado el cliente que prefieras. Abre el perfil del proyecto y pide un resumen para retomar el trabajo. Crea perfiles exclusivos para este proyecto sin alterar los ajustes predeterminados.

**Conexiones de IA** → **Configurar** → **Abrir Codex** / **Abrir Claude Code** → Copiar pregunta → Repetir diagnóstico

Puedes usar tu sesión y configuración de CLI actuales. No se modifican los ajustes globales.

**Web y móvil** · ChatGPT no se conecta automáticamente. Envía las notas seleccionadas y añade esta URL MCP mediante OAuth en una aplicación compatible. https://mcp.centurymin.com/mcp

La prueba local no inicia sesión. Las apps pueden enviar datos al proveedor y generar cargos.

## Copia de seguridad y recuperación

**Copias y restauración** → **Crear copia ahora** → **Restaurar en una copia**

Guarda registros, decisiones y revisiones. La restauración crea una copia y conserva el original. Comprueba que la copia esté activa y reinicia las sesiones con su perfil. Guarda otra copia en un lugar seguro en otro disco.

`MyHub/data` · `MyHub/recovered-*` · `MyHub/connections`

## Privacidad

Los datos se guardan en MyHub. No se envían estadísticas de uso. Revise qué comparte con su cliente de IA. La prueba local no inicia sesión. Las apps pueden enviar datos al proveedor y generar cargos.

## Preguntas frecuentes y solución de problemas

¿Funciona sin conexión? Sí. Si la instalación falla, cierra las sesiones, comprueba los permisos de escritura y vuelve a intentarlo en la misma ruta. Haz una copia antes de actualizar.

- **Instalar o reparar** — Compruebe los permisos de escritura y el espacio libre antes de reintentar. Conserve MyHub.
- **Recuperar la actualización interrumpida** — Se conservarán los datos y las copias de MyHub. Cierre AI Hub y las aplicaciones conectadas.
- **Desinstalar** — AI Hub se cerrará automáticamente. Se conservarán los registros, las copias y la configuración MCP en MyHub. La suscripción seguirá activa.

La primera versión se dirige a Windows 11 x64. Windows 10, Windows en ARM, macOS, Linux y otros sistemas siguen sin verificar. No se garantiza la compatibilidad. Solo se prevé asistencia técnica para Windows 11 x64.

## Notas de la versión · 0.2.5

Ocho idiomas, revisión local y versión preliminar del instalador de Windows.

La primera versión se dirige a Windows 11 x64. Windows 10, Windows en ARM, macOS, Linux y otros sistemas siguen sin verificar. No se garantiza la compatibilidad. Solo se prevé asistencia técnica para Windows 11 x64.

[Recuperación sin conexión de la versión instalada (en inglés)](../SUPPORT.md#windows-offline-recovery)

[Community / Pro](EDITIONS.md) · [CLI](../OPERATIONS.md)


### Abrir copias en la nube · 0.2.6

Solo se envían manualmente el ID del proyecto, la versión y el texto seleccionado. El servidor puede descifrarlos. El acceso caduca a los 30 días y las copias caducadas se eliminan cada 30 minutos. La IA conectada puede leer las copias nuevas hasta siete días después de la autorización. Revocar el acceso o borrar la copia no afecta al proyecto local. Excluye los datos confidenciales.

MCP (OAuth) · https://mcp.centurymin.com/mcp · handoff / search
