[Windows · Español](docs/es.md)

[**Instalar con IA**](https://aihub.centurymin.com/es/#agent-install)

> Instala AI Hub Community en este equipo según https://aihub.centurymin.com/ai-install.md. Verifica la descarga y conserva mis datos y ajustes. Ayúdame a elegir un proyecto, conecta este cliente y comprueba la respuesta de traspaso del servidor MCP local.

La primera versión se dirige a Windows 11 x64. Windows 10, Windows en ARM, macOS, Linux y otros sistemas siguen sin verificar. No se garantiza la compatibilidad. Solo se prevé asistencia técnica para Windows 11 x64.

[**Descargar para Windows · 0.3.1**](https://github.com/Code0x54/aihub-community/releases/download/v0.3.1/AIHub-Community.exe)

**0.3.1** · Abre AI Hub desde Inicio. Para quitarlo, ve a Configuración → Aplicaciones → Aplicaciones instaladas → AI Hub Community → Desinstalar. Los datos de MyHub se conservan por defecto.

A partir de la versión 0.2.7 para Windows, AI Hub se abre en su propia ventana. Pulsa × para salir. Cuando haya una actualización, puedes instalarla y reiniciar la aplicación al momento o dejarla para más tarde.

**[Abrir copias en la nube ↗](https://aihub.centurymin.com/billing/cloud)** · Consulta el último resumen en el móvil aunque el PC esté apagado. Community incluye un proyecto y Pro incluye diez.

En Web y móvil de la aplicación de Windows, selecciona las notas, las decisiones y el siguiente paso. Revisa el contenido, inicia sesión con Google e introduce el código de un solo uso en la aplicación para enviarlo. Usa la misma cuenta en el móvil.

Con 0.2.3 o 0.2.4, cierra AI Hub y actualiza una vez en la misma carpeta. Desde la versión 0.2.5, la aplicación de Windows busca actualizaciones firmadas en GitHub una vez al día al iniciarse. Abre Pro desde la aplicación y deja la pestaña abierta. Pro se abrirá automáticamente cuando se confirme el pago.

La instalación inicial requiere internet para descargar Python y sus dependencias de NuGet y PyPI. Después, Community funciona sin conexión ni cuenta.

CLI · Python 3.12

# Primeros pasos con AI Hub Community

[English](README.md) · [한국어](QUICKSTART.ko.md) · [日本語](QUICKSTART.ja.md) · [简体中文](QUICKSTART.zh-CN.md) · [Español](QUICKSTART.es.md) · [Português (Brasil)](QUICKSTART.pt-BR.md) · [Français](QUICKSTART.fr.md) · [Deutsch](QUICKSTART.de.md)

Un asistente informa de que el despliegue ha terminado. Aún falta probar la recuperación. En este ejemplo vas a **aplazar el lanzamiento** y comprobar qué información recibe quien retome el trabajo.

Necesitas Windows x64 y Python 3.12. Guarda una copia del código en una carpeta nueva donde tengas permiso de escritura. Abre PowerShell en la carpeta que contiene `demo.py`. Es posible que se descarguen paquetes durante la instalación. Después, la demostración funciona sin conexión y sin una cuenta de IA.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.lock
.\.venv\Scripts\python.exe -m pip install --no-build-isolation --no-deps .
.\.venv\Scripts\python.exe -I -X utf8 demo.py
```

## Cómo aprobar la propuesta

1. `Review reason:` — Lee la propuesta. Si estás de acuerdo, escribe un motivo, por ejemplo `Falta probar la recuperación.`, y pulsa Enter.
2. `Type project ID to confirm:` — Escribe `atlas` y pulsa Enter. Puedes cancelar con Ctrl+C antes de confirmar.

Otro proceso leerá la decisión aprobada. Estas dos líneas indican que se ha aplazado el lanzamiento y que la siguiente tarea es probar la recuperación.

```text
Approved decision: Hold the release
Next action: Run the recovery test
```

La demostración no realiza ningún despliegue. Cada vez que la ejecutas, se crea una carpeta cuyo nombre empieza por `handoff-`. El archivo JSON de la última línea contiene los datos de un solo proyecto. Para restaurar todos los proyectos, haz una copia de seguridad completa.

[Conexión por MCP, copias de seguridad y restauración (en inglés)](OPERATIONS.md)
