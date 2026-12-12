"""
บอทรับยศตามภูมิภาคและจังหวัด (77 จังหวัด)
ติดตั้ง:  pip install -U discord.py
ใช้งาน:   python region_bot.py
สิทธิ์ที่บอทต้องมี: Manage Roles  (และยศของบอทต้องอยู่สูงกว่ายศภาค/จังหวัด)
ในเซิร์ฟเวอร์พิมพ์  /setup_region  (เฉพาะแอดมิน) เพื่อส่งแผงเลือกยศ
"""
import discord
from discord import app_commands
from discord.ext import commands

TOKEN = "MTU4MTM0MjE1ODY0NzIwMTgwNQ.G1c6En.FntTa_acrKj_hsaZLi-3gCY3NsjAAo6MudAkH4"
IMAGE_URL = "https://example.com/banner.png"  # ลิงก์รูปแบนเนอร์ (ใส่รูปของคุณเอง)
EMBED_COLOR = 0x00A2FF

# ---------------- ข้อมูลภาค / จังหวัด ----------------
REGIONS = {
    "ภาคเหนือ": {
        "emoji": "⛰️",
        "provinces": ["เชียงราย", "เชียงใหม่", "น่าน", "พะเยา", "แพร่",
                      "แม่ฮ่องสอน", "ลำปาง", "ลำพูน", "อุตรดิตถ์"],
    },
    "ภาคอีสาน": {
        "emoji": "🌾",
        "provinces": ["กาฬสินธุ์", "ขอนแก่น", "ชัยภูมิ", "นครพนม", "นครราชสีมา",
                      "บึงกาฬ", "บุรีรัมย์", "มหาสารคาม", "มุกดาหาร", "ยโสธร",
                      "ร้อยเอ็ด", "เลย", "สกลนคร", "สุรินทร์", "ศรีสะเกษ",
                      "หนองคาย", "หนองบัวลำภู", "อุดรธานี", "อุบลราชธานี", "อำนาจเจริญ"],
    },
    "ภาคกลาง": {
        "emoji": "🏙️",
        "provinces": ["กรุงเทพมหานคร", "กำแพงเพชร", "ชัยนาท", "นครนายก", "นครปฐม",
                      "นครสวรรค์", "นนทบุรี", "ปทุมธานี", "พระนครศรีอยุธยา", "พิจิตร",
                      "พิษณุโลก", "เพชรบูรณ์", "ลพบุรี", "สมุทรปราการ", "สมุทรสงคราม",
                      "สมุทรสาคร", "สิงห์บุรี", "สุโขทัย", "สุพรรณบุรี", "สระบุรี",
                      "อ่างทอง", "อุทัยธานี"],
    },
    "ภาคตะวันออก": {
        "emoji": "🏖️",
        "provinces": ["จันทบุรี", "ฉะเชิงเทรา", "ชลบุรี", "ตราด", "ปราจีนบุรี",
                      "ระยอง", "สระแก้ว"],
    },
    "ภาคตะวันตก": {
        "emoji": "🏞️",
        "provinces": ["กาญจนบุรี", "ตาก", "ประจวบคีรีขันธ์", "เพชรบุรี", "ราชบุรี"],
    },
    "ภาคใต้": {
        "emoji": "🌴",
        "provinces": ["กระบี่", "ชุมพร", "ตรัง", "นครศรีธรรมราช", "นราธิวาส",
                      "ปัตตานี", "พังงา", "พัทลุง", "ภูเก็ต", "ยะลา",
                      "ระนอง", "สงขลา", "สตูล", "สุราษฎร์ธานี"],
    },
}

# ชื่อยศทั้งหมดที่บอทจัดการ (ใช้ตอนลบยศเก่า / รีเซ็ต)
ALL_ROLE_NAMES = set(REGIONS.keys())
for _r in REGIONS.values():
    ALL_ROLE_NAMES.update(_r["provinces"])


async def get_or_create_role(guild: discord.Guild, name: str) -> discord.Role:
    role = discord.utils.get(guild.roles, name=name)
    if role is None:
        role = await guild.create_role(name=name, reason="ระบบเลือกยศภูมิภาค")
    return role


# ---------------- เลือกจังหวัด (แสดงเฉพาะคนกด) ----------------
class ProvinceSelect(discord.ui.Select):
    def __init__(self, region: str):
        self.region = region
        options = [discord.SelectOption(label=p) for p in REGIONS[region]["provinces"]]
        super().__init__(
            placeholder=f"กรุณาเลือกจังหวัดของคุณใน {region}",
            options=options,
        )

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        member, guild = interaction.user, interaction.guild
        province = self.values[0]

        try:
            region_role = await get_or_create_role(guild, self.region)
            province_role = await get_or_create_role(guild, province)

            # ลบยศภาค/จังหวัดเก่าที่ไม่ใช่อันใหม่
            old = [r for r in member.roles
                   if r.name in ALL_ROLE_NAMES and r not in (region_role, province_role)]
            if old:
                await member.remove_roles(*old, reason="เปลี่ยนภูมิภาค/จังหวัด")
            await member.add_roles(region_role, province_role, reason="เลือกภูมิภาค/จังหวัด")
        except discord.Forbidden:
            return await interaction.followup.send(
                "❌ บอทไม่มีสิทธิ์จัดการยศ (ตรวจสอบสิทธิ์ Manage Roles และลำดับยศของบอท)",
                ephemeral=True)

        await interaction.followup.send(
            f"✅ รับยศ **{self.region}** และ **{province}** เรียบร้อยแล้ว", ephemeral=True)


class ProvinceView(discord.ui.View):
    def __init__(self, region: str):
        super().__init__(timeout=180)
        self.add_item(ProvinceSelect(region))


# ---------------- แผงหลัก (ถาวร) ----------------
class RegionSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(
                label=name,
                description=f"คลิกที่นี่เพื่อเลือก{name}",
                emoji=data["emoji"],
            )
            for name, data in REGIONS.items()
        ]
        super().__init__(
            custom_id="region_select",
            placeholder="กรุณาเลือกภาคของคุณ",
            options=options,
        )

    async def callback(self, interaction: discord.Interaction):
        region = self.values[0]
        await interaction.response.send_message(
            view=ProvinceView(region), ephemeral=True)
        # รีเซ็ตช่องเลือกภาคให้กลับเป็น placeholder
        await interaction.message.edit(view=RegionPanel())


class ResetButton(discord.ui.Button):
    def __init__(self):
        super().__init__(
            custom_id="region_reset",
            label="รีเซ็ตยศจังหวัด",
            emoji="⭐",
            style=discord.ButtonStyle.danger,
        )

    async def callback(self, interaction: discord.Interaction):
        member = interaction.user
        old = [r for r in member.roles if r.name in ALL_ROLE_NAMES]
        if not old:
            return await interaction.response.send_message(
                "คุณยังไม่มียศภาค/จังหวัดให้รีเซ็ต", ephemeral=True)
        try:
            await member.remove_roles(*old, reason="รีเซ็ตยศภูมิภาค")
        except discord.Forbidden:
            return await interaction.response.send_message(
                "❌ บอทไม่มีสิทธิ์จัดการยศ", ephemeral=True)
        await interaction.response.send_message(
            "🔄 รีเซ็ตยศภาคและจังหวัดเรียบร้อยแล้ว", ephemeral=True)


class RegionPanel(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)  # timeout=None + custom_id = ใช้ได้ต่อหลังรีสตาร์ท
        self.add_item(RegionSelect())
        self.add_item(ResetButton())


# ---------------- บอท ----------------
class MainBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.members = True
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        self.add_view(RegionPanel())
        await self.tree.sync()

    async def on_ready(self):
        print(f"ออนไลน์แล้ว: {self.user} ({self.user.id})")


bot = MainBot()


@bot.tree.command(name="setup_region", description="ส่งแผงเลือกยศภาคและจังหวัด")
@app_commands.default_permissions(administrator=True)
@app_commands.guild_only()
async def setup_region(interaction: discord.Interaction):
    embed = discord.Embed(
        title="📢 : รับยศตามภูมิภาคและจังหวัด",
        color=EMBED_COLOR,
    )
    if IMAGE_URL.startswith(("http://", "https://")) and "example.com" not in IMAGE_URL:
        embed.set_image(url=IMAGE_URL)
    embed.set_footer(text="ระบบเลือกยศอัตโนมัติ")

    await interaction.channel.send(embed=embed, view=RegionPanel())
    await interaction.response.send_message("✅ ส่งแผงเรียบร้อย", ephemeral=True)


if __name__ == "__main__":
    bot.run(TOKEN)