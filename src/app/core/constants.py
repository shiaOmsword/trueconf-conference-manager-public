from enum import StrEnum

class GroupRights(StrEnum):
    ADDRESS_BOOK_EDITING = "address_book_editing"
    MAKE_CALLS = "make_calls"
    CREATE_GROUP_CONFERENCE = "create_group_conference"
    SCREEN_SHARING = "screen_sharing"
    REMOTE_DESKTOP_CONTROL = "remote_desktop_control"
    SLIDESHOW = "slideshow"
    CAN_CONTROL_OTHERS_DESKTOPS = "can_control_others_desktops"
    OTHERS_CAN_CONTROL_MY_DESKTOP = "others_can_control_my_desktop"
    RECEIVE_FILE = "receive_file"
    CONFERENCE_RECORDING = "conference_recording"
    OPERATOR_RIGHTS = "operator_rights"


class Roles(StrEnum):
    ARBITRAL = "arbitral"
    CLAIMAIN = "claimant"
    RESPONDENT = "respondent"