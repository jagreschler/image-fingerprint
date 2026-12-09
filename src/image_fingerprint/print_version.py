from importlib.metadata import version


class PrintVersion:
    def call(self, *, package_name: str) -> str:
        package_version = version(package_name)
        return package_version
