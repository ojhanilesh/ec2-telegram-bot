import telebot
import boto3
import os
from dotenv import load_dotenv
from datetime import datetime

# Load environment variables
load_dotenv()

API_KEY = os.getenv("API_KEY")
AWS_ACCESS_KEY = os.getenv("AWS_ACCESS_KEY")
AWS_SECRET_KEY = os.getenv("AWS_SECRET_KEY")
INSTANCE_ID = "i-00c31f5b2f1a997cb"
REGION = "ap-south-1"

bot = telebot.TeleBot(API_KEY)

ec2 = boto3.client(
    "ec2",
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY,
    region_name=REGION
)

# ✅ Start Command
@bot.message_handler(commands=['start'])
def start(message):
    commands = """
Welcome to AWS EC2 Automation Bot 🔥
Available Commands:
/status - Get EC2 Instance Status
/start_ec2 - Start EC2 Instance
/stop_ec2 - Stop EC2 Instance
/reboot_ec2 - Reboot EC2 Instance
/ip - Get Public IP
/details - Full EC2 Details
/change_type <type> - Change Instance Type (e.g., /change_type t3.small)
/protect_on - Enable Termination Protection
/protect_off - Disable Termination Protection
"""
    bot.reply_to(message, commands)

# ✅ Check Status
@bot.message_handler(commands=['status'])
def status(message):
    response = ec2.describe_instances(InstanceIds=[INSTANCE_ID])
    state = response['Reservations'][0]['Instances'][0]['State']['Name']
    bot.reply_to(message, f"✅ EC2 Instance Status: {state}")

# ✅ Start EC2
@bot.message_handler(commands=['start_ec2'])
def start_ec2(message):
    ec2.start_instances(InstanceIds=[INSTANCE_ID])
    bot.reply_to(message, "✅ EC2 Instance Starting...")

# ✅ Stop EC2
@bot.message_handler(commands=['stop_ec2'])
def stop_ec2(message):
    ec2.stop_instances(InstanceIds=[INSTANCE_ID])
    bot.reply_to(message, "❌ EC2 Instance Stopping...")

# ✅ Reboot EC2
@bot.message_handler(commands=['reboot_ec2'])
def reboot_ec2(message):
    ec2.reboot_instances(InstanceIds=[INSTANCE_ID])
    bot.reply_to(message, "🔄 EC2 Instance Rebooting...")

# ✅ Get Public IP
@bot.message_handler(commands=['ip'])
def get_ip(message):
    response = ec2.describe_instances(InstanceIds=[INSTANCE_ID])
    public_ip = response['Reservations'][0]['Instances'][0].get('PublicIpAddress', 'No Public IP')
    bot.reply_to(message, f"🌐 Public IP: {public_ip}")

# ✅ Get Full Details
@bot.message_handler(commands=['details'])
def get_details(message):
    response = ec2.describe_instances(InstanceIds=[INSTANCE_ID])
    instance = response['Reservations'][0]['Instances'][0]

    instance_id = instance['InstanceId']
    state = instance['State']['Name']
    instance_type = instance['InstanceType']
    public_ip = instance.get('PublicIpAddress', 'No Public IP')
    private_ip = instance['PrivateIpAddress']
    launch_time = instance['LaunchTime'].strftime("%Y-%m-%d %H:%M:%S")

    details = f"""
🖥 EC2 Details:
Instance ID: {instance_id}
State: {state}
Type: {instance_type}
Public IP: {public_ip}
Private IP: {private_ip}
Launch Time: {launch_time}
"""
    bot.reply_to(message, details)

# ✅ Change Instance Type
@bot.message_handler(commands=['change_type'])
def change_type(message):
    try:
        new_type = message.text.split()[1]
        ec2.stop_instances(InstanceIds=[INSTANCE_ID])
        waiter = ec2.get_waiter('instance_stopped')
        waiter.wait(InstanceIds=[INSTANCE_ID])
        ec2.modify_instance_attribute(InstanceId=INSTANCE_ID, InstanceType={'Value': new_type})
        ec2.start_instances(InstanceIds=[INSTANCE_ID])
        bot.reply_to(message, f"✅ Instance type changed to {new_type}")
    except:
        bot.reply_to(message, "⚠ Error! Use command like: /change_type t3.small")

# ✅ Enable Termination Protection
@bot.message_handler(commands=['protect_on'])
def protect_on(message):
    ec2.modify_instance_attribute(InstanceId=INSTANCE_ID, DisableApiTermination={'Value': True})
    bot.reply_to(message, "🔒 Termination Protection ENABLED")

# ✅ Disable Termination Protection
@bot.message_handler(commands=['protect_off'])
def protect_off(message):
    ec2.modify_instance_attribute(InstanceId=INSTANCE_ID, DisableApiTermination={'Value': False})
    bot.reply_to(message, "🔓 Termination Protection DISABLED")

bot.polling()
