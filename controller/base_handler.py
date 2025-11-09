class BaseHandler:
    def __init__(self, repository, service):
        self.repository = repository
        self.service = service

    def handler(self, *args, **kwargs):
        raise NotImplementedError()
