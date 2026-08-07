# Lab Chat con Claude

Material para las clases de Pildoras de Programacion donde probamos el API de Anthropic. Hay dos cosas dentro:

- `app.py` es una app de chat hecha en Streamlit.
- `curso_claude_api.ipynb` es el notebook que vamos viendo paso a paso en clase.

Esta todo en Python y lo mas pelado posible, sin frameworks raros, para que se vea lo que esta pasando por debajo.


## Como ejecutarlo (con uv)

Primero clona el repo:

```bash
git clone https://github.com/pildorasdeprogramacion/lab-chat-claude.git
cd lab-chat-claude
```

Si no tienes uv instalado, ese es el siguiente paso. En macOS o Linux:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

En Windows desde PowerShell:

```powershell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Despues, configura tu API key (lo explico abajo) y ya puedes lanzar la app de chat:

```bash
uv run streamlit run app.py
```

Te abre el navegador en `http://localhost:8501`. O si lo que quieres es el notebook:

```bash
uv run jupyter lab curso_claude_api.ipynb
```

uv se encarga de instalar las dependencias la primera vez, no hay que hacer nada mas.


## La API key va en un .env

La clave no se mete a mano cada vez, se carga desde un archivo `.env` usando python-dotenv. Para que funcione:

1. Copia el `.env.example` y renombralo a `.env`.
2. Edita el `.env` y pega tu clave:

```
ANTHROPIC_API_KEY=sk-ant-tu-clave-real
```

La clave la sacas de https://platform.claude.com en la seccion de API Keys. Ojo, el API se paga por token aparte de la suscripcion de Claude.ai (Pro o Max), son cosas distintas.

El `.env` esta en el `.gitignore` para que no se te suba por accidente a un repo.


## Lo que puedes trastear

En la app hay varios controles. Los basicos son el modelo (Haiku para ir rapido y barato, Sonnet para el dia a dia, Opus si quieres mas potencia), la temperatura de 0 a 1, y la instruccion de sistema que define como se comporta el asistente.

Despues hay una casilla que se llama "Enviar el historial completo" que es la mas interesante para entender como funciona el API. Si la activas, en cada peticion se envian todos los mensajes anteriores y el modelo se acuerda del contexto. Si la desactivas, se manda solo el ultimo mensaje y el modelo no se acuerda de nada de lo que hablasteis antes. Esto sirve para ver que el API en si no tiene memoria, la memoria la pones tu mandando el historial. Una buena prueba es preguntar algo, desactivar la casilla, y luego preguntarle "que te acabo de preguntar?" a ver que pasa.

Tambien estan los controles avanzados:

- **Prefilling**: texto con el que el asistente empieza su respuesta. Si pones `{` lo fuerzas a soltar JSON.
- **Stop sequences**: textos que cuando aparecen hacen que pare de generar. Se separan por coma (por ejemplo `###`, `FIN`).


## Estructura

```
lab-chat-claude/
  app.py                   # la app de chat (Streamlit)
  curso_claude_api.ipynb   # el notebook del curso
  pyproject.toml           # dependencias para uv
  uv.lock                  # versiones exactas, para que a todos les funcione igual
  .env.example             # plantilla de la API key
  .gitignore               # para que el .env no se suba
  LICENSE                  # MIT
  README.md                # este archivo
```

---

Pildoras de Programacion. Material de clase.
