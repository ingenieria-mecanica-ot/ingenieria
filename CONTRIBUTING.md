# Manual de uso del repositorio

Para toda persona del departamento, y para el Claude que use. Cómo se calcula y se documenta está en `.claude/rules/normas-de-trabajo.md`; acá está cómo se trabaja en GitHub.

## Reglas básicas
1. `main` es la versión oficial. Nadie escribe directo ahí: todo entra por pull request (pedido de cambio).
2. Una tarea = una rama = un pull request. Las ramas duran días, no meses.
3. Cada persona trabaja en la carpeta de su subproyecto. Para tocar la de otro, se lo pide al responsable o le abre un pull request.
4. Cada persona usa su propia cuenta de GitHub y de Claude. No se comparten cuentas ni claves.
5. Una contraseña o clave nunca entra al repositorio. Si entró, se cambia en el momento: borrar el archivo no alcanza, porque queda en la historia.
6. CAD, STEP, modelos y reportes nuevos de RISA, y bibliografía van a Google Drive. Ningún archivo de más de 50 MB entra al repositorio.

## Niveles
| Nivel | Dónde vive | Quién decide |
|---|---|---|
| Departamento | `.claude/rules/`, `plantillas/`, `plugin/` | Equipo `normas` |
| Proyecto | `proyectos/<proyecto>/CLAUDE.md` | Responsables de sus subproyectos |
| Subproyecto | `proyectos/<proyecto>/<subproyecto>/` | Su responsable |
| Tarea | Una rama y un pull request | Quien la hace |

## Muchas personas en el mismo proyecto
Un subproyecto es **una parte de lo que se construye** (Scrapper, Arcos, Cintas), no una persona ni una especialidad. Lleva el mismo código y nombre que su carpeta de Drive.

1. Cada subproyecto tiene **un** responsable y todos los participantes que haga falta. Una persona puede estar en muchos.
2. La especialidad (mecánica, electrónica, compras) no crea carpetas: es un dato de la tarea en Notion.
3. Si dos o más personas trabajan a la vez en un subproyecto, se divide por **sistema** (por ejemplo, `traslacion/`). Cada sistema tiene su `ESTADO.md`, sus decisiones y su prefijo de códigos. Así nadie edita el mismo archivo que otro.
4. Lo que une dos subproyectos (cargas, medidas, bulones compartidos) se escribe una sola vez, en el `CLAUDE.md` del proyecto, y lo acuerdan los dos responsables.
5. Dos personas no trabajan en la misma rama. Si una tarea es de dos, se parte en dos tareas.

| Dato | Lugar único |
|---|---|
| Quién hace qué y para cuándo; reuniones | Notion |
| Qué se decidió, con qué supuestos y cómo se calculó | Este repositorio |
| CAD, modelos, reportes y PDF finales | Google Drive |

## El ciclo de una tarea
1. Traer lo último de `main` a la rama, al empezar y cada vez que se retoma: `git fetch origin main` y `git merge origin/main`.
2. Crear la rama: `usuario/subproyecto-tema` (por ejemplo, `juan/carpa-anclajes`). Las de Claude empiezan con `claude/`.
3. Trabajar y guardar en commits chicos, con un mensaje que diga qué cambió.
4. Cerrar con la skill `handoff`: actualiza el registro del subproyecto.
5. Abrir el pull request y completar la plantilla.
6. Quien corresponda lo lee y aprueba. Se integra a `main` y la rama se borra.

Los códigos de decisiones y supuestos llevan el prefijo de su sistema y el siguiente número libre de `main` recién actualizado. Si una decisión reemplaza a otra, la fila vieja se marca «Reemplazada por» y el motivo va a `DESCARTES.md`. Cada subproyecto puede tener su propio arranque de hilo, como `proyectos/nomade/scrapper/HILOS.md`.

## Zonas
| Zona | Carpetas | Qué exige |
|---|---|---|
| Protegida | `.github/`, `.claude/`, `.claude-plugin/`, `CLAUDE.md` de la raíz, `CONTRIBUTING.md`, `kit/`, `plugin/`, `solidworks-estructural/`, `fea-uniones/`, `idea-statica-uniones/`, `plantillas/`, `herramientas/calcbook/metodologia/`, `herramientas/simulacion/` | Pull request con 1 aprobación del equipo `normas`, distinta del autor. Con dos personas en el equipo, ninguna cambia una norma sin la otra |
| Subproyecto | `proyectos/` | Pull request. GitHub avisa al responsable, que integra |
| Común | `macros/` y el resto de `herramientas/` | Pull request |

## Uso de Claude
1. Claude actúa con la cuenta y los permisos de quien lo usa. Esa persona responde por lo que integra.
2. Claude no aprueba pull requests ni cambia permisos, reglas o miembros. Eso lo hace una persona en github.com.
3. Los proyectos de Claude y su memoria no se comparten entre personas. Lo que vale para todos se escribe en este repositorio.
4. Cada persona crea su proyecto con los bloques de `herramientas/proyectos-claude.md` e instala el entorno con `herramientas/instalar-entorno.md`.

## Roles
| Rol | Permiso | Quiénes |
|---|---|---|
| Dueño de la organización | Owner | Dos personas |
| Equipo `normas` | Write | Dos: quien administra el departamento y la persona que designe |
| Equipo `ingenieria` | Write | Quienes producen |
| Equipo `consulta` | Read | Quienes solo leen |

Quien entra al repositorio ve todas las carpetas. Clientes y proveedores no entran: reciben los PDF por Drive.

## Alta
1. Cuenta de GitHub con el correo de trabajo y verificación en dos pasos con una aplicación, no por SMS.
2. Un dueño la invita a la organización y la suma a su equipo.
3. Conecta GitHub en Claude e instala el entorno.
4. Hace un pull request de práctica.
5. Si es responsable de un subproyecto, se agrega en `.github/CODEOWNERS` y en el `CLAUDE.md` del proyecto.

## Baja
Un dueño la quita de la organización el mismo día. Su subproyecto pasa a otro responsable con un handoff.

## Reglas de `main`
Las configura un dueño en Settings → Rules → Rulesets. En repositorios privados requieren el plan GitHub Team. **Hasta que se activen, estas reglas son un acuerdo: GitHub no las hace cumplir.**

**Ruleset de rama `main`** (destino: rama por defecto; lista de excepciones vacía; estado: Active)
- Restrict deletions: sí.
- Block force pushes: sí.
- Require a pull request before merging: sí, con 0 aprobaciones generales.
- Dismiss stale pull request approvals when new commits are pushed: sí.
- Require conversation resolution before merging: sí.
- Require review from Code Owners: **no**. Un responsable único no puede aprobar su propio pedido y quedaría trabado.

**Ruleset de rama `zona-protegida`** (mismo destino)
- **Hasta designar a la segunda persona:** en la lista de excepciones va el equipo `normas`, con «For pull requests only». Nadie más puede cambiar la zona, y quien administra no queda trabado con sus propios pedidos. Al designarla, se quita la excepción.
- Require a pull request before merging → Required reviewers: equipo `normas`, 1 aprobación, con estos patrones:
```
/.github/**
/.claude/**
/.claude-plugin/**
/CLAUDE.md
/CONTRIBUTING.md
/kit/**
/plugin/**
/solidworks-estructural/**
/fea-uniones/**
/idea-statica-uniones/**
/plantillas/**
/herramientas/calcbook/metodologia/**
/herramientas/simulacion/**
```

**Ruleset de envío `archivos`**
- Restrict file size: 50 MB.

**Ajustes generales** (Settings → General): Automatically delete head branches, sí.

**Prueba después de activar:** un pull request que toca las normas tiene que quedar bloqueado hasta las aprobaciones, y un envío directo a `main` tiene que ser rechazado.
