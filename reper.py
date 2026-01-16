# t.me/Mr3rf1  <3
# Eski khasti beri manba bezan :|
from telethon.sync import TelegramClient
from telethon.tl.functions.channels import JoinChannelRequest
from telethon.errors.rpcerrorlist import PhoneNumberInvalidError
from telethon import functions
from os import listdir, mkdir
from sys import argv
from re import search
from colorama import Fore
import asyncio, argparse
import sys

argument_parser = argparse.ArgumentParser(description='A tool for reporting telegram channels by t.me/mr3rf1', add_help=False)
argument_parser.add_argument('-an', '--add-number', help='Add a new account')
argument_parser.add_argument('-r', '--run', help='To get count and run', type=int)
argument_parser.add_argument('-t', '--target', help='Enter target', type=str)
argument_parser.add_argument('-m', '--mode', help='set reason of reports', choices=['spam', 'fake_account', 'violence', 'child_abuse', 'pornography', 'geoirrelevant'])
argument_parser.add_argument('-re', '--reasons', help='shows list of reasons', action='store_true')
argument_parser.add_argument('-h', '--help', action='store_true')
command_line_args = argument_parser.parse_args()

try:
    mkdir('sessions')
except: 
    pass

session_files = listdir('sessions')
session_files.sort()
# Cập nhật API credentials - người dùng cần thay thế bằng của họ
api_id = 39956261  # Thay bằng api_id của bạn
api_hash = '500306d34ffe358758a7cc6758b14d5d'  # Thay bằng api_hash của bạn

if command_line_args.help:
    print(f'''Help:
  -an {Fore.LIGHTBLUE_EX}NUMBER{Fore.RESET}, --add-number {Fore.LIGHTBLUE_EX}NUMBER{Fore.RESET} ~> {Fore.YELLOW}add account to script{Fore.RESET}
  example: python3 {argv[0]} -an {Fore.LIGHTBLUE_EX}+1512****{Fore.RESET}

  -r {Fore.LIGHTBLUE_EX}COUNT{Fore.RESET}, --run {Fore.LIGHTBLUE_EX}COUNT{Fore.RESET} ~> {Fore.YELLOW}set count of reports{Fore.RESET}
  -t {Fore.LIGHTBLUE_EX}TARGET{Fore.RESET}, --target {Fore.LIGHTBLUE_EX}TARGET{Fore.RESET} ~> {Fore.YELLOW}set target (without @){Fore.RESET}
  -m {Fore.LIGHTBLUE_EX}MODE{Fore.RESET}, --mode {Fore.LIGHTBLUE_EX}MODE{Fore.RESET} ~> {Fore.YELLOW}set type of reports (spam,...){Fore.RESET}
  example: python3 {argv[0]} -r {Fore.LIGHTBLUE_EX}1000{Fore.RESET} -t {Fore.LIGHTBLUE_EX}mmdChannel{Fore.RESET} -m {Fore.LIGHTBLUE_EX}spam{Fore.RESET}

  -re, --reasons ~> {Fore.YELLOW}show list of reasons for reporting{Fore.RESET}
  -h, --help ~> {Fore.YELLOW}show help{Fore.RESET}''')
elif command_line_args.reasons:
    print(f'''List of reasons:
    {Fore.YELLOW}*{Fore.RESET} spam
    {Fore.YELLOW}*{Fore.RESET} fake_account
    {Fore.YELLOW}*{Fore.RESET} violence
    {Fore.YELLOW}*{Fore.RESET} child_abuse
    {Fore.YELLOW}*{Fore.RESET} pornography
    {Fore.YELLOW}*{Fore.RESET} geoirrelevant''')
elif command_line_args.add_number is not None:
    phone_number = command_line_args.add_number
    
    async def add_account_async():
        if session_files:
            # Sửa raw string cho regex
            account_numbers = [int(search(r'Ac(\d+)\.session', session_file).group(1)) for session_file in session_files]
            account_numbers.sort()
            last_account_number = int(search(r'Ac(\d+)\.session', session_files[-1]).group(1))
            new_account_num = account_numbers[-1] + 1
            session_path = f'sessions/Ac{new_account_num}'
        else:
            session_path = 'sessions/Ac1'
        
        telegram_client = TelegramClient(session_path, api_id, api_hash)
        
        try:
            await telegram_client.start(phone_number)
            print(f' [{Fore.GREEN}✅{Fore.RESET}] Your account added successfully :D')
            return True
        except PhoneNumberInvalidError:
            print(f' [{Fore.RED}!{Fore.RESET}] The phoneNumber was invalid!{Fore.RESET}')
            return False
        except Exception as e:
            print(f' [{Fore.RED}!{Fore.RESET}] Error: {e}')
            return False
        finally:
            if telegram_client.is_connected():
                await telegram_client.disconnect()
    
    # Chạy async function
    asyncio.run(add_account_async())
    
elif command_line_args.add_number is None and command_line_args.run is not None and command_line_args.target is not None and command_line_args.mode is not None:
    if not session_files:
        print(f' [{Fore.RED}!{Fore.RESET}] Please {Fore.RED}add an account{Fore.RESET} to reporting!')
        exit(0)
    else:
        report_count = int(command_line_args.run)
        target_channel = command_line_args.target
        
        async def report_channel(telegram_client):
            async with telegram_client as client:
                current_user = await client.get_entity('self')
                current_user_name = current_user.first_name
                try:
                    recent_messages = await client.get_messages(target_channel, limit=3)
                except ValueError:
                    print(f' [{Fore.RED}!{Fore.RESET}] The link of channel was invalid!')
                    return
                except Exception as e:
                    print(f' [{Fore.RED}!{Fore.RESET}] Error getting messages: {e}')
                    return
                    
                message_ids = []
                for message in recent_messages:
                    message_ids.append(message.id)
                    
                channel_exists = False
                async for dialog in client.iter_dialogs():
                    if dialog.is_channel:
                        if dialog.entity.username == target_channel:
                            channel_exists = True
                            break
                            
                if not channel_exists:
                    try:
                        await client(JoinChannelRequest(target_channel))
                        await asyncio.sleep(1)
                    except Exception as e:
                        print(f' [{Fore.RED}!{Fore.RESET}] Error joining channel: {e}')
                        return
                        
                for report_iteration in range(report_count):
                    try:
                        report_message = f"This channel sends offensive content - {command_line_args.mode}"
                        report_result = await client(functions.messages.ReportRequest(
                            peer=target_channel,
                            id=message_ids,
                            option=b'',
                            message=report_message
                        ))
                        
                        if report_result:
                            print(f" [{Fore.GREEN}✅{Fore.RESET}] Reported :) Ac:{Fore.YELLOW}{current_user_name}{Fore.RESET} count:{Fore.LIGHTBLUE_EX}{report_iteration+1}{Fore.RESET}")
                        else:
                            print(f" [{Fore.RED}!{Fore.RESET}] Error :( Ac:{Fore.YELLOW}{current_user_name}{Fore.RESET}, count:{Fore.LIGHTBLUE_EX}{report_iteration+1}{Fore.RESET}")
                    except Exception as e:
                        print(f" [{Fore.RED}!{Fore.RESET}] Report failed Ac:{Fore.YELLOW}{current_user_name}{Fore.RESET}, count:{Fore.LIGHTBLUE_EX}{report_iteration+1}{Fore.RESET}, error: {e}")
                    
                    # Delay giữa các lần report để tránh bị chặn
                    await asyncio.sleep(0.5)
        
        async def run_all_accounts():
            reporting_tasks = []
            for account_number in range(1, len(session_files) + 1):
                client = TelegramClient(f'sessions/Ac{account_number}', api_id, api_hash)
                reporting_tasks.append(report_channel(client))
            
            # Chạy tất cả tasks
            await asyncio.gather(*reporting_tasks, return_exceptions=True)
        
        # Chạy event loop
        asyncio.run(run_all_accounts())
        
elif command_line_args.add_number is None and command_line_args.run is not None and (command_line_args.target is None or command_line_args.mode is None):
    print(f" [{Fore.RED}!{Fore.RESET}] Please use this format{Fore.RED}~>{Fore.RESET} python3 {argv[0]} -r 10000 -t mmdChannel -m reportReason")
elif command_line_args.add_number is None and command_line_args.run is None and command_line_args.target is None and command_line_args.mode is None:
    # Sửa raw string cho ASCII art
    print(rf"""
    _____    _ __    t.me/{Fore.MAGENTA}Mr3rf1{Fore.RESET}    💀
   |_   _|__| |  _ \ ___ _ __   ___ _ __
     | |/ _ \ | |_) / _ \ '_ \ / _ \ '__|
     | |  __/ |  _ <  __/ |_) |  __/ |
     |_|\___|_|_| \_\___| .__/ \___|_|
                         |_|
     github.com/e811-py
{Fore.YELLOW}-----------------------------------------------{Fore.RESET}
 a tool for reporting telegram channels by @Mr3rf1
 use --help to see help: python3 {argv[0]} --help
    """)