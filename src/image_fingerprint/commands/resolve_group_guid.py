from image_fingerprint.commands.new_uuid4 import NewUuid4
from image_fingerprint.commands.read_filename_guid import ReadFilenameGuid
from image_fingerprint.value_objects.grouped_file import GroupedFile


class ResolveGroupGuid:
    def call(
        self,
        *,
        members: tuple[GroupedFile, ...],
        new_guid: NewUuid4,
    ) -> str | None:
        reader = ReadFilenameGuid()
        found: list[str] = []
        ordered = sorted(members, key=lambda member: member.path)
        for member in ordered:
            guid = reader.call(filename=member.path)
            if guid is None:
                continue
            same = guid.lower() in {earlier.lower() for earlier in found}
            if same:
                continue
            found.append(guid)
        if len(found) > 1:
            return None
        if len(found) == 1:
            return found[0]
        return new_guid.call()
