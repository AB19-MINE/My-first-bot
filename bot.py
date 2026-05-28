from typing import Final
from telegram import Update
from telegram.ext import Application,CommandHandler,MessageHandler,filters,ContextTypes,ConversationHandler
import json
import random
import os

ask_answer=1
Token: Final ="8735946625:AAGEa06x4ES1yEXwtJp9IvpdFnwVhEeYOso"

#command func
async def startCommand(update:Update,context:ContextTypes.DEFAULT_TYPE):
    name=update.effective_user.first_name
    await update.message.reply_text(f"Hi {name},Nice meeting you")
    
async def helpCommand(update:Update,context:ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("I'm a simple chating bot that you can chat when ever you want.")
    
#responses
def load_data(filename):
    with open(filename,"r") as file:
        return json.load(file)
        
def responed(user:str,data:list)->str:
    user=user.lower()
    for i in data:
        for pattern in i["patterns"]:
            if pattern in user:
                return random.choice(i["responses"])
    return"" 
       
def save(info:str):
    data=load_data("learn.json")
    data.append(info)
    
    with open("learn.json","w")as file:
        json.dump(data,file,indent=2)

            
#message handling
async def handel_M(update:Update,context:ContextTypes.DEFAULT_TYPE):
    message_type:str=update.message.chat.type
    text:str=update.message.text
    chat_data=load_data("chat_fixed.json")+load_data("learn.json")
    spoke=responed(text,chat_data)
    if spoke:
        await update.message.reply_text(spoke)
    else:
        context.user_data["unknown data"]= text
        await update.message.reply_text("I don't understand can you teach me 'skip' to skip")
        return ask_answer
        
async def learning(update:Update,context:ContextTypes.DEFAULT_TYPE):
    answer=update.message.text
    if answer.lower()=="skip":
        await update.message.reply_text("Okay")
        return ConversationHandler.END
    oinput=context.user_data.get("unknown data")
    newe={"patterns":[oinput.lower()],
        "responses":[answer]
        }    
    save(newe)
    await update.message.reply_text("Thanks I learn something new")
    return ConversationHandler.END
    
    
#main function
if __name__=="__main__":
    print("starting")
    
    #commands 
    app=Application.builder().token(Token).build()
    app.add_handler(CommandHandler("start",startCommand))
    app.add_handler(CommandHandler("help",helpCommand))
    #messages
    conv_handler = ConversationHandler(
        entry_points=[MessageHandler(filters.TEXT & ~filters.COMMAND, handel_M)],
        states={
            ask_answer: [MessageHandler(filters.TEXT & ~filters.COMMAND, learning)]
        },
        fallbacks=[]
    )
    
    app.add_handler(conv_handler)
    #polling
    print("polling...")
    app.run_polling(poll_interval=3)
