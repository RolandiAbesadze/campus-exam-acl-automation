import yaml

def generate_room_commands(room, dns_server):
    """აგენერირებს Cisco IOS ბრძანებების სიას ერთი კონკრეტული ოთახისთვის."""
    commands = []
    
    parent_if = room["parent_interface"]
    vlan_id = room["vlan_id"]
    sub_if = f"{parent_if}.{vlan_id}"
    
    # 1. ფიზიკური და Sub-interface კონფიგურაცია
    commands.append(f"interface {parent_if}")
    commands.append("no shutdown")
    commands.append(f"interface {sub_if}")
    commands.append(f"encapsulation dot1Q {vlan_id}")
    commands.append(f"ip address {room['gateway_ip']} {room['subnet_mask']}")
    
    # თუ ლექტორმა ან ადმინმა ოთახი გამორთო (enabled: false), ვთიშავთ ინტერფეისს
    if room["enabled"]:
        commands.append("no shutdown")
    else:
        commands.append("shutdown")
        
    commands.append("exit")
    
    # 2. DHCP Pool კონფიგურაცია (თუ ჩართულია)
    if room.get("dhcp_enabled"):
        pool_name = f"ROOM_{room['room_number']}"
        commands.append(f"ip dhcp excluded-address {room['gateway_ip']} {room['excluded_end']}")
        commands.append(f"ip dhcp pool {pool_name}")
        commands.append(f"network {room['subnet_network']} {room['subnet_mask']}")
        commands.append(f"default-router {room['gateway_ip']}")
        commands.append(f"dns-server {dns_server}")
        commands.append("exit")
        
    return commands


# --- მთავარი გაშვების ბლოკი (Dry-Run) ---
if __name__ == "__main__":
    with open("network_intent.yaml", "r", encoding="utf-8") as file:
        intent = yaml.safe_load(file)
        
    dns = intent["global_settings"]["dns_server"]
    
    print("=== DRY-RUN: დაგენერირებული Cisco ბრძანებები ===\n")
    
    for room in intent["rooms"]:
        print(f"--- ოთახი {room['room_number']} (VLAN {room['vlan_id']}) ---")
        cmds = generate_room_commands(room, dns)
        for cmd in cmds:
            print(f"  {cmd}")
        print()
