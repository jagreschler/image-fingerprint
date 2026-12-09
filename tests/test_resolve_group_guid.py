from datetime import datetime

from image_fingerprint.commands.resolve_group_guid import ResolveGroupGuid
from image_fingerprint.value_objects.grouped_file import GroupedFile
from tests.rename_plan_doubles import GuidList

GUID = "AAAAAAAA-BBBB-1CCC-0DDD-EEEEEEEEEEEE"


def test_same_guid_in_either_case_is_reused_as_written() -> None:
    members = (
        GroupedFile(group=1, path=f"{GUID}-original.JPG"),
        GroupedFile(group=1, path=f"{GUID.lower()}.JPG"),
    )
    command = ResolveGroupGuid()
    found = command.call(
        members=members,
        new_guid=GuidList(),
        times={member.path: datetime(2020, 1, 1) for member in members},
    )
    assert found == GUID
