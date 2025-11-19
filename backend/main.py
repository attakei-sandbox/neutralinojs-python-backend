import logging

from neutralinojs_extension import (  # type: ignore[unresolved-import]
    Event,
    Host,
    NeutralinojsExtension,
)

app = NeutralinojsExtension()
logger = logging.getLogger(__name__)


@app.event("helloExtension")
def _hello_extension(app: NeutralinojsExtension, data: dict):
    app.logger.debug(f"Received data: {data}")
    text = f"Square is {data['testValue'] * data['testValue']}"
    app.send("app.broadcast", Event(event="showMessage", data=text))


def main():
    logger.info("Start backend...")
    host = Host.from_stdin()
    logger.debug("Host info: %s", host)
    app.start(host)


if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG)
    main()
