import pytest

from image_fingerprint.commands.read_filename_guid import ReadFilenameGuid

GUID = "6a3c314e-2ce5-425d-8899-aa5b01072e4a"


@pytest.mark.parametrize(
    "filename",
    [
        f"{GUID}.JPG",
        f"{GUID}-original.jpg",
        f"{GUID}-orig.jpg",
        f"{GUID}-original-extra.jpg",
        f"{GUID}-edit-px.jpg",
        f"{GUID}-edit-px-01.jpg",
        f"trip/{GUID}-edited-2020-01-02-03-04-05.JPEG",
        f"{GUID}-edited-2020-01-02-03-04-05-2.jpg",
    ],
)
def test_guid_names_yield_that_guid(filename: str) -> None:
    command = ReadFilenameGuid()
    assert command.call(filename=filename) == GUID


@pytest.mark.parametrize(
    "filename",
    [
        "IMG_0001.JPG",
        f"copy-{GUID}.jpg",
    ],
)
def test_other_names_have_no_guid(filename: str) -> None:
    command = ReadFilenameGuid()
    assert command.call(filename=filename) is None


def test_uppercase_non_v4_guid_is_returned_as_written() -> None:
    guid = "AAAAAAAA-BBBB-1CCC-0DDD-EEEEEEEEEEEE"
    command = ReadFilenameGuid()
    assert command.call(filename=f"{guid}-edited.JPG") == guid
