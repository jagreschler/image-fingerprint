from uuid import uuid4


class NewUuid4:
    def call(self) -> str:
        return str(uuid4())
