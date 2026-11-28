class WorkspaceDatabaseStub:
    def __init__(self, workspaces):
        self.workspaces = {workspace["id"]: workspace for workspace in workspaces}
        self.calls = 0

    def get_user_workspaces(self, _user_id):
        self.calls += 1
        return list(self.workspaces.values())
