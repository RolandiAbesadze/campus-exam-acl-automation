import yaml
from netmiko import ConnectHandler
from dry_run import generate_room_commands

# 1. ვკითხულობთ ორივე YAML ფაილს
with open("inventory.yaml", "r", encoding="utf-8") as file:
    inventory = yaml.safe_load(file)

with open("network_intent.yaml", "r", encoding="utf-8") as file:
    intent = yaml.safe_load(file)

router_params = inventory["core_router"]
dns = intent["global_settings"]["dns_server"]

# 2. ჯერ ვშლით ძველ სატესტო sub-interface-ს, შემდეგ ვამატებთ 23-ვე ოთახს
all_commands = []

for room in intent["rooms"]:
    room_cmds = generate_room_commands(room, dns)
    all_commands.extend(room_cmds)

# 3. ვუკავშირდებით Core-Router-ს და ვაგზავნით ბრძანებებს
print("მიმდინარეობს ძველი კონფიგურაციის გასუფთავება და 23 ოთახის გაშვება...")
with ConnectHandler(**router_params) as connection:
    connection.enable()
    
    config_output = connection.send_config_set(all_commands)
    print("\n--- როუტერის პასუხი (CLI Log) ---")
    print(config_output)
    
    save_output = connection.save_config()
    print("\n--- მეხსიერებაში შენახვა ---")
    print(save_output)
