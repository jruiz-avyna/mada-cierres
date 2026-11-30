# MADA Salones · Panel de Cierres

Panel interactivo para seguir la compra de salones de MADA Salones SL: cada salón es un **Cierre** con 4 etapas (carta de intención, propuesta de contrato, fecha de firma y fecha de cierre del traspaso), precios pedido y real, y un calendario mensual con las fechas límite.

Módulos:

- **Calendario**: vista mensual con las fechas límite de todas las etapas.
- **Cierres**: una tarjeta por salón con sus etapas, precios (traspaso pedido y real) ROI calculados (ROI real = utilidad real ÷ traspaso real; ROI de ellos = utilidad dicha ÷ traspaso pedido) y utilidad anual (real y la que dice el vendedor, en €, admite negativos), cada par con su diferencia. La utilidad dicha se toma de la tabla de Cuentas del cierre (anualizada si hay menos de 12 meses); se puede escribir otra cifra encima («a mano», campo `utilDichaFija`) y volver a la de Cuentas con «Usar la de Cuentas». Si la tabla está vacía, se usa la escrita a mano. Barra superior para ordenar por nº de cierre, traspaso pedido, traspaso real, ROI real, ROI de ellos, utilidad real o utilidad dicha (mayor a menor o al revés) y filtrar por un rango «Desde / Hasta» de cualquiera de esos campos. Los cierres sin el dato van al final y los caídos siempre al final. El orden y el filtro son de cada persona y no se guardan en los datos. Encima de las tarjetas hay una tabla resumen (una fila por cierre: estado, siguiente paso, precios, ahorro, ROI y utilidades) que sigue el mismo orden y filtro; sus cabeceras también ordenan, el nombre lleva a la tarjeta y la fila de totales no cuenta los caídos.
- **Cuentas**: cuenta de resultados de los últimos 12 meses de cada cierre (ingresos, gastos de personal, de local y de explotación). Calcula totales, IVA, utilidad, margen, años para recuperar el traspaso y el ROI de ellos (utilidad anual —anualizada si hay menos de 12 meses— ÷ traspaso pedido). Las cabeceras de los meses son editables y admite pegar bloques desde Excel. Cada cierre tiene un selector «Los ingresos vienen: Con IVA / Sin IVA»: con IVA se resta el 21 % para obtener los ingresos netos; sin IVA el total de ingresos ya es el neto. El botón «Descargar PDF» genera en la propia página un PDF A4 apaisado con la tabla completa (12 meses y total anual) y el resumen; usa la capacidad `downloads` del artifact.
- **Gastos**: registro de los gastos del proyecto (abogados, notaría, tasaciones, señales…), asignados a un cierre o generales. Calcula base e IVA, pendiente de pago, gasto en cierres caídos y reparto por categoría, cierre y pagador. Se puede copiar a Excel. Los gastos de cada cierre se suman a su inversión en Cuentas.
- **Crédito**: línea de crédito de Jafet a MADA Salones SL (límite 500.000 €, 4 % anual, solo intereses). Registra entradas de dinero y devoluciones de capital con fecha valor, concepto, destino, forma, referencia y cuenta. Calcula el interés día a día (saldo × tipo ÷ 365, desde la fecha valor incluida) y lo agrupa por mes, a pagar el último día del mes. Permite registrar cada pago de intereses, ver el cálculo por tramos y copiarlo a Excel. Los vencimientos aparecen en el Calendario. Las condiciones (límite, tipo, base, plazo, retención) se editan en el propio módulo.
- **Usuarios** (solo administradores): alta y baja de usuarios del panel.

Publicado como artefacto de Claude: https://claude.ai/artifact/6Q6ubdoKkcAVkMa2BXPdoc

## Estructura

| Archivo | Qué es |
| --- | --- |
| `src/panel.html` | Todo el código del panel (HTML, CSS y JavaScript) en un solo archivo. **Es el único archivo que se edita.** |
| `build.py` | Genera `dist/app.js` (el código) y `dist/index.html` (la página con los datos). |
| `dist/` | Resultado del build. No se sube al repositorio. |

El artefacto publicado tiene dos archivos:

- `app.js`: todo el código del panel (estilos, pantallas y lógica). **Es lo único que se publica al cambiar el código.**
- `index.html`: los datos cifrados y la lista de usuarios (`<script id="vault">`), la carga de `app.js` y una copia de seguridad del código (`<script id="app-inline">`) por si `app.js` faltara. La escribe el propio panel cada vez que alguien guarda.

`src/panel.html` conserva la línea `<script type="application/json" id="vault">__VAULT_JSON__</script>`: `build.py` la usa para separar el código de los datos. No la borres ni la dupliques.

## Cómo funciona el guardado

- Los datos (salones, precios, fechas) van **cifrados** dentro de la página (AES-256-GCM).
- Cada usuario tiene su contraseña. Con ella se descifra la clave de los datos (PBKDF2-SHA256, 600.000 iteraciones). Las contraseñas no se guardan en ningún sitio.
- Al guardar, el panel cifra los datos y publica una nueva versión de sí mismo. Solo puede hacerlo quien tenga sesión en claude.ai con permiso de edición del artefacto.
- Roles: **Administrador** (edita y gestiona usuarios) y **Lector** (solo ve).

## Cómo hacer cambios

1. Edita `src/panel.html`.
2. Prueba en local: `python3 build.py` y abre `dist/index.html` en el navegador. Sin datos, sale la pantalla de "Primera vez". Para guardar en local hace falta el entorno de Claude, así que en local solo se revisa el aspecto.
3. Haz commit y push, o abre un pull request para que lo revise el otro.

## Cómo publicar una versión nueva sin perder datos

Los datos viven **solo en el artefacto publicado** (en su `index.html`), no en este repositorio. Para publicar código nuevo:

1. `python3 build.py`
2. Publica **solo** `dist/app.js` en el mismo artefacto, como `app.js`, sin tocar `index.html` (en Claude: `publish_files` en modo `patch` con ese único archivo). Lo puede hacer Claude en una conversación.

No publiques nunca `dist/index.html` en el artefacto: lleva un panel vacío y se perderían los usuarios y los datos. La copia de seguridad del código que va dentro de `index.html` se actualiza sola la próxima vez que alguien guarde.

Si alguna vez hace falta publicar `index.html` (por ejemplo, para recuperar el panel), hay que copiar antes el `vault` publicado en un `vault.json` (está en `.gitignore`, no se sube nunca) y generar con `python3 build.py --vault vault.json`.

## Seguridad

- Nunca subas `vault.json` ni contraseñas al repositorio.
- Mantén el repositorio **privado**. Los datos van cifrados, pero el código no tiene por qué ser público.
- Quitar a un usuario le impide volver a entrar. Para revocar del todo el acceso de alguien habría que cambiar la clave de los datos (pendiente de implementar).
