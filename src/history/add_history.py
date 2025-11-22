from src.history.history_config import history_manager


def add_command_in_history(command, args):
    if command[0] in ['rm', 'cp', 'mp']:
        history_manager.add_command(command, args, True)
    history_manager.add_command(command, args)

