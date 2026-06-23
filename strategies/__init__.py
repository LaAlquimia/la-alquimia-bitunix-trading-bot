class BaseStrategy:
    """
    Clase base para la definición de estrategias de trading en Bitunix.
    Cualquier estrategia personalizada en la carpeta 'strategies' debe heredar de esta clase.
    """
    def __init__(self, client, logger):
        self.client = client
        self.logger = logger
        self.name = self.__class__.__name__

    def on_init(self):
        """Metodo ejecutado al iniciar o cargar la estrategia por el bot principal."""
        self.logger.info(f"Estrategia {self.name} inicializada.")

    def on_tick(self):
        """Metodo de ejecucion periodica (cada 'tick' del bucle principal del bot)."""
        pass
