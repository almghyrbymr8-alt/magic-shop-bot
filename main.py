import discord
from discord.ext import commands
import asyncio
from datetime import datetime
import os
import json
import logging
from pathlib import Path

# إعداد التسجيل (Logging)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

TOKEN = os.getenv("DISCORD_TOKEN")
PREFIX = "!"

if not TOKEN:
    logger.error("DISCORD_TOKEN غير معرّف في المتغيرات البيئية")
    exit(1)

intents = discord.Intents.all()
bot = commands.Bot(command_prefix=PREFIX, intents=intents)

# معرّفات الغرف
ROOM_OFFERS = 1496519384456499280
ROOM_BROADCAST = 1496519302206197902
ROOM_REVIEWS = 1508526576659206144
ROOM_INVOICES = 1514008313178886394
ROOM_SUGGESTIONS = 1509280016784036093
ADMIN_ROLE_ID = 1496519085842759771

# مسارات ملفات البيانات
DATA_DIR = Path("data")
PRODUCTS_FILE = DATA_DIR / "products.json"
INVOICES_FILE = DATA_DIR / "invoices.json"
REVIEWS_FILE = DATA_DIR / "reviews.json"
SUGGESTIONS_FILE = DATA_DIR / "suggestions.json"

# إنشاء مجلد البيانات إذا لم يكن موجوداً
DATA_DIR.mkdir(exist_ok=True)

# متغيرات البيانات
products = []
invoices = []
reviews = []
suggestions = []
invoice_counter = 0

# دوال حفظ وتحميل البيانات
def load_data():
    """تحميل جميع البيانات من الملفات"""
    global products, invoices, reviews, suggestions, invoice_counter
    
    try:
        if PRODUCTS_FILE.exists():
            with open(PRODUCTS_FILE, 'r', encoding='utf-8') as f:
                products = json.load(f)
            logger.info(f"تم تحميل {len(products)} منتج")
        
        if INVOICES_FILE.exists():
            with open(INVOICES_FILE, 'r', encoding='utf-8') as f:
                invoices_data = json.load(f)
                # تحويل بيانات الفواتير للعودة من JSON
                for inv in invoices_data:
                    invoices.append(inv)
                    if inv["id"] > invoice_counter:
                        invoice_counter = inv["id"]
            logger.info(f"تم تحميل {len(invoices)} فاتورة")
        
        if REVIEWS_FILE.exists():
            with open(REVIEWS_FILE, 'r', encoding='utf-8') as f:
                reviews = json.load(f)
            logger.info(f"تم تحميل {len(reviews)} تقييم")
        
        if SUGGESTIONS_FILE.exists():
            with open(SUGGESTIONS_FILE, 'r', encoding='utf-8') as f:
                suggestions = json.load(f)
            logger.info(f"تم تحميل {len(suggestions)} اقتراح")
    
    except Exception as e:
        logger.error(f"خطأ في تحميل البيانات: {e}")

def save_products():
    """حفظ المنتجات في ملف JSON"""
    try:
        with open(PRODUCTS_FILE, 'w', encoding='utf-8') as f:
            json.dump(products, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"خطأ في حفظ المنتجات: {e}")

def save_invoices():
    """حفظ الفواتير في ملف JSON"""
    try:
        with open(INVOICES_FILE, 'w', encoding='utf-8') as f:
            json.dump(invoices, f, ensure_ascii=False, indent=2, default=str)
    except Exception as e:
        logger.error(f"خطأ في حفظ الفواتير: {e}")

def save_reviews():
    """حفظ التقييمات في ملف JSON"""
    try:
        with open(REVIEWS_FILE, 'w', encoding='utf-8') as f:
            json.dump(reviews, f, ensure_ascii=False, indent=2, default=str)
    except Exception as e:
        logger.error(f"خطأ في حفظ التقييمات: {e}")

def save_suggestions():
    """حفظ الاقتراحات في ملف JSON"""
    try:
        with open(SUGGESTIONS_FILE, 'w', encoding='utf-8') as f:
            json.dump(suggestions, f, ensure_ascii=False, indent=2, default=str)
    except Exception as e:
        logger.error(f"خطأ في حفظ الاقتراحات: {e}")

def is_admin(ctx):
    """التحقق من أن المستخدم مشرف"""
    role = discord.utils.get(ctx.author.roles, id=ADMIN_ROLE_ID)
    return role is not None

# الأحداث
@bot.event
async def on_ready():
    logger.info(f"✅ {bot.user} متصل الآن!")
    print(f"{bot.user} متصل الآن!")
    # البوت أون لاين مع نشاط جميل
    activity = discord.Activity(type=discord.ActivityType.watching, name="𝐌.𝐒 ．𝐒𝐲𝐬𝐭𝐞𝐦 ✨")
    await bot.change_presence(status=discord.Status.online, activity=activity)

@bot.event
async def on_command_error(ctx, error):
    """معالجة أخطاء الأوامر"""
    if isinstance(error, commands.CheckFailure):
        await ctx.send("❌ ليس لديك صلاحيات كافية لتنفيذ هذا الأمر")
        logger.warning(f"محاولة وصول غير مصرح من {ctx.author} للأمر {ctx.command}")
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(f"❌ الرجاء إدخال جميع المعاملات المطلوبة: {error.param}")
    elif isinstance(error, commands.BadArgument):
        await ctx.send("❌ خطأ في نوع البيانات المدخلة")
    else:
        await ctx.send(f"❌ حدث خطأ: {str(error)}")
        logger.error(f"خطأ في الأمر {ctx.command}: {error}")

# الأوامر
@bot.command(name="اوامر")
async def help_command(ctx):
    """عرض قائمة الأوامر"""
    try:
        embed = discord.Embed(title="𝐌.𝐒 ．𝐒𝐲𝐬𝐭𝐞𝐦 - الأوامر", color=0x00ff00)
        embed.add_field(name="!عرض [اسم] [السعر] [الوصف]", value="إضافة منتج (للمشرفين)", inline=False)
        embed.add_field(name="!المنتجات", value="عرض المنتجات", inline=False)
        embed.add_field(name="!برودكسات [الرسالة]", value="إعلان (للمشرفين)", inline=False)
        embed.add_field(name="!فاتورة [المستخدم] [المبلغ] [السبب]", value="فاتورة جديدة (للمشرفين)", inline=False)
        embed.add_field(name="!دفع [رقم]", value="تحديد فاتورة مدفوعة", inline=False)
        embed.add_field(name="!الفاتورة [رقم]", value="عرض فاتورة", inline=False)
        embed.add_field(name="!تقيم [المستخدم] [1-5] [التعليق]", value="إضافة تقييم (للمشرفين)", inline=False)
        embed.add_field(name="!التقيمات", value="عرض التقييمات", inline=False)
        embed.add_field(name="!اقتراح [الاقتراح]", value="إرسال اقتراح", inline=False)
        embed.add_field(name="!الاقتراحات", value="عرض الاقتراحات (للمشرفين)", inline=False)
        await ctx.send(embed=embed)
    except Exception as e:
        logger.error(f"خطأ في أمر الأوامر: {e}")
        await ctx.send("❌ حدث خطأ في عرض الأوامر")

@bot.command(name="عرض")
@commands.check(is_admin)
async def add_product(ctx, name: str, price: str, *, description: str):
    """إضافة منتج جديد"""
    try:
        # التحقق من صحة البيانات
        if not name or len(name) > 100:
            await ctx.send("❌ اسم المنتج يجب أن يكون بين 1 و 100 حرف")
            return
        
        if not price or len(price) > 50:
            await ctx.send("❌ السعر يجب أن يكون بين 1 و 50 حرف")
            return
        
        if not description or len(description) > 500:
            await ctx.send("❌ الوصف يجب أن يكون بين 1 و 500 حرف")
            return
        
        product = {
            "name": name,
            "price": price,
            "description": description,
            "added_by": ctx.author.name,
            "added_at": datetime.now().isoformat()
        }
        products.append(product)
        save_products()
        
        channel = bot.get_channel(ROOM_OFFERS)
        if channel:
            embed = discord.Embed(title=f"🛒 {name}", color=0x00ff00)
            embed.add_field(name="السعر", value=price, inline=False)
            embed.add_field(name="الوصف", value=description, inline=False)
            embed.set_footer(text=f"أضيف بواسطة {ctx.author.name}")
            await channel.send(embed=embed)
        
        await ctx.send(f"✅ تم إضافة المنتج **{name}**")
        logger.info(f"تم إضافة منتج جديد: {name} بواسطة {ctx.author.name}")
    
    except Exception as e:
        logger.error(f"خطأ في إضافة منتج: {e}")
        await ctx.send("❌ حدث خطأ في إضافة المنتج")

@bot.command(name="المنتجات")
async def list_products(ctx):
    """عرض جميع المنتجات"""
    try:
        if not products:
            await ctx.send("❌ لا توجد منتجات حالياً")
            return
        
        embed = discord.Embed(title="📦 قائمة المنتجات", color=0x00ff00)
        for i, p in enumerate(products, 1):
            embed.add_field(
                name=f"{i}. {p['name']}",
                value=f"السعر: {p['price']}\n{p['description']}",
                inline=False
            )
        await ctx.send(embed=embed)
        logger.info(f"تم عرض المنتجات بواسطة {ctx.author.name}")
    
    except Exception as e:
        logger.error(f"خطأ في عرض المنتجات: {e}")
        await ctx.send("❌ حدث خطأ في عرض المنتجات")

@bot.command(name="برودكسات")
@commands.check(is_admin)
async def broadcast(ctx, *, message: str):
    """إرسال إعلان"""
    try:
        if not message or len(message) > 2000:
            await ctx.send("❌ الرسالة يجب أن تكون بين 1 و 2000 حرف")
            return
        
        channel = bot.get_channel(ROOM_BROADCAST)
        if channel:
            embed = discord.Embed(title="📢 إعلان", description=message, color=0xff0000)
            embed.set_footer(text=f"من {ctx.author.name}")
            await channel.send(embed=embed)
        
        await ctx.send("✅ تم إرسال الإعلان")
        logger.info(f"تم إرسال إعلان بواسطة {ctx.author.name}")
    
    except Exception as e:
        logger.error(f"خطأ في الإعلان: {e}")
        await ctx.send("❌ حدث خطأ في إرسال الإعلان")

@bot.command(name="فاتورة")
@commands.check(is_admin)
async def create_invoice(ctx, member: discord.Member, amount: str, *, reason: str):
    """إنشاء فاتورة جديدة"""
    try:
        global invoice_counter
        
        # التحقق من صحة البيانات
        if not member:
            await ctx.send("❌ المستخدم المحدد غير موجود")
            return
        
        if not amount or len(amount) > 50:
            await ctx.send("❌ المبلغ يجب أن يكون بين 1 و 50 حرف")
            return
        
        if not reason or len(reason) > 500:
            await ctx.send("❌ السبب يجب أن يكون بين 1 و 500 حرف")
            return
        
        invoice_counter += 1
        invoice = {
            "id": invoice_counter,
            "member_id": member.id,
            "member_name": member.name,
            "amount": amount,
            "reason": reason,
            "paid": False,
            "created_by": ctx.author.name,
            "created_at": datetime.now().isoformat(),
            "paid_at": None
        }
        invoices.append(invoice)
        save_invoices()
        
        channel = bot.get_channel(ROOM_INVOICES)
        if channel:
            embed = discord.Embed(title=f"🧾 فاتورة #{invoice_counter}", color=0xffa500)
            embed.add_field(name="المستخدم", value=member.mention, inline=False)
            embed.add_field(name="المبلغ", value=amount, inline=False)
            embed.add_field(name="السبب", value=reason, inline=False)
            embed.add_field(name="الحالة", value="❌ غير مدفوعة", inline=False)
            embed.set_footer(text=f"تم الإنشاء بواسطة {ctx.author.name}")
            await channel.send(embed=embed)
        
        await ctx.send(f"✅ تم إنشاء فاتورة #{invoice_counter} لـ {member.mention}")
        logger.info(f"تم إنشاء فاتورة #{invoice_counter} للمستخدم {member.name}")
    
    except Exception as e:
        logger.error(f"خطأ في إنشاء فاتورة: {e}")
        await ctx.send("❌ حدث خطأ في إنشاء الفاتورة")

@bot.command(name="دفع")
@commands.check(is_admin)
async def mark_paid(ctx, invoice_id: int):
    """تحديد فاتورة كمدفوعة"""
    try:
        if invoice_id < 1:
            await ctx.send("❌ رقم الفاتورة يجب أن يكون موجب")
            return
        
        for inv in invoices:
            if inv["id"] == invoice_id:
                if inv["paid"]:
                    await ctx.send(f"⚠️ الفاتورة #{invoice_id} مدفوعة بالفعل")
                    return
                
                inv["paid"] = True
                inv["paid_at"] = datetime.now().isoformat()
                save_invoices()
                await ctx.send(f"✅ تم تحديد الفاتورة #{invoice_id} كمدفوعة")
                logger.info(f"تم تحديد الفاتورة #{invoice_id} كمدفوعة بواسطة {ctx.author.name}")
                return
        
        await ctx.send(f"❌ لا توجد فاتورة برقم {invoice_id}")
    
    except Exception as e:
        logger.error(f"خطأ في تحديث الفاتورة: {e}")
        await ctx.send("❌ حدث خطأ في تحديث الفاتورة")

@bot.command(name="الفاتورة")
async def show_invoice(ctx, invoice_id: int):
    """عرض فاتورة معينة"""
    try:
        if invoice_id < 1:
            await ctx.send("❌ رقم الفاتورة يجب أن يكون موجب")
            return
        
        for inv in invoices:
            if inv["id"] == invoice_id:
                status = "✅ مدفوعة" if inv["paid"] else "❌ غير مدفوعة"
                embed = discord.Embed(title=f"🧾 فاتورة #{invoice_id}", color=0xffa500)
                embed.add_field(name="المستخدم", value=f"<@{inv['member_id']}>", inline=False)
                embed.add_field(name="المبلغ", value=inv["amount"], inline=False)
                embed.add_field(name="السبب", value=inv["reason"], inline=False)
                embed.add_field(name="الحالة", value=status, inline=False)
                embed.set_footer(text=f"تم الإنشاء: {inv['created_at']}")
                await ctx.send(embed=embed)
                logger.info(f"تم عرض الفاتورة #{invoice_id} بواسطة {ctx.author.name}")
                return
        
        await ctx.send(f"❌ لا توجد فاتورة برقم {invoice_id}")
    
    except Exception as e:
        logger.error(f"خطأ في عرض الفاتورة: {e}")
        await ctx.send("❌ حدث خطأ في عرض الفاتورة")

@bot.command(name="تقيم")
@commands.check(is_admin)
async def add_review(ctx, member: discord.Member, rating: int, *, comment: str):
    """إضافة تقييم لمستخدم"""
    try:
        # التحقق من صحة البيانات
        if not member:
            await ctx.send("❌ المستخدم المحدد غير موجود")
            return
        
        if rating < 1 or rating > 5:
            await ctx.send("❌ التقييم يجب أن يكون بين 1 و 5")
            return
        
        if not comment or len(comment) > 500:
            await ctx.send("❌ التعليق يجب أن يكون بين 1 و 500 حرف")
            return
        
        review = {
            "member_id": member.id,
            "member_name": member.name,
            "rating": rating,
            "comment": comment,
            "added_by": ctx.author.name,
            "added_at": datetime.now().isoformat()
        }
        reviews.append(review)
        save_reviews()
        
        channel = bot.get_channel(ROOM_REVIEWS)
        if channel:
            stars = "⭐" * rating
            embed = discord.Embed(title=f"📝 تقييم لـ {member.name}", color=0xffff00)
            embed.add_field(name="التقييم", value=stars, inline=False)
            embed.add_field(name="التعليق", value=comment, inline=False)
            embed.set_footer(text=f"بواسطة {ctx.author.name}")
            await channel.send(embed=embed)
        
        await ctx.send(f"✅ تم إضافة تقييم لـ {member.mention}")
        logger.info(f"تم إضافة تقييم للمستخدم {member.name} بواسطة {ctx.author.name}")
    
    except Exception as e:
        logger.error(f"خطأ في إضافة تقييم: {e}")
        await ctx.send("❌ حدث خطأ في إضافة التقييم")

@bot.command(name="التقيمات")
async def list_reviews(ctx):
    """عرض جميع التقييمات"""
    try:
        if not reviews:
            await ctx.send("❌ لا توجد تقييمات بعد")
            return
        
        embed = discord.Embed(title="📊 جميع التقييمات", color=0xffff00)
        for i, r in enumerate(reviews, 1):
            stars = "⭐" * r["rating"]
            embed.add_field(
                name=f"{i}. {r['member_name']}",
                value=f"{stars}\n{r['comment']}",
                inline=False
            )
        await ctx.send(embed=embed)
        logger.info(f"تم عرض التقييمات بواسطة {ctx.author.name}")
    
    except Exception as e:
        logger.error(f"خطأ في عرض التقييمات: {e}")
        await ctx.send("❌ حدث خطأ في عرض التقييمات")

@bot.command(name="اقتراح")
async def add_suggestion(ctx, *, suggestion: str):
    """إضافة اقتراح"""
    try:
        # التحقق من صحة البيانات
        if not suggestion or len(suggestion) > 1000:
            await ctx.send("❌ الاقتراح يجب أن يكون بين 1 و 1000 حرف")
            return
        
        suggestion_data = {
            "member_id": ctx.author.id,
            "member_name": ctx.author.name,
            "suggestion": suggestion,
            "created_at": datetime.now().isoformat()
        }
        suggestions.append(suggestion_data)
        save_suggestions()
        
        channel = bot.get_channel(ROOM_SUGGESTIONS)
        if channel:
            embed = discord.Embed(title="💡 اقتراح جديد", color=0x00ffff)
            embed.add_field(name="المستخدم", value=ctx.author.mention, inline=False)
            embed.add_field(name="الاقتراح", value=suggestion, inline=False)
            embed.set_footer(text=ctx.author.name)
            await channel.send(embed=embed)
        
        await ctx.send(f"✅ تم إرسال اقتراحك، شكراً لك!")
        logger.info(f"تم إضافة اقتراح من {ctx.author.name}")
    
    except Exception as e:
        logger.error(f"خطأ في إضافة اقتراح: {e}")
        await ctx.send("❌ حدث خطأ في إرسال الاقتراح")

@bot.command(name="الاقتراحات")
@commands.check(is_admin)
async def list_suggestions(ctx):
    """عرض جميع الاقتراحات"""
    try:
        if not suggestions:
            await ctx.send("❌ لا توجد اقتراحات بعد")
            return
        
        embed = discord.Embed(title="📋 جميع الاقتراحات", color=0x00ffff)
        for i, s in enumerate(suggestions, 1):
            embed.add_field(
                name=f"{i}. {s['member_name']}",
                value=s['suggestion'],
                inline=False
            )
        await ctx.send(embed=embed)
        logger.info(f"تم عرض الاقتراحات بواسطة {ctx.author.name}")
    
    except Exception as e:
        logger.error(f"خطأ في عرض الاقتراحات: {e}")
        await ctx.send("❌ حدث خطأ في عرض الاقتراحات")

# تشغيل البوت
if __name__ == "__main__":
    load_data()
    try:
        bot.run(TOKEN)
    except Exception as e:
        logger.error(f"خطأ في تشغيل البوت: {e}")
