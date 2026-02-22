from urlextract import URLExtract
from wordcloud import WordCloud
import pandas as pd
from collections import Counter
import emoji
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
import matplotlib.font_manager as fm
import os

# Load Windows Emoji Font
emoji_font_path = "C:/Windows/Fonts/seguiemj.ttf"
emoji_font = None
if os.path.exists(emoji_font_path):
    emoji_font = fm.FontProperties(fname=emoji_font_path)
    plt.rcParams['font.family'] = emoji_font.get_name()
else:
    st.warning("⚠️ Emoji font not found. Emojis may not render properly in plots.")

extract = URLExtract()

# ------------------ Stats ------------------

def fetch_stats(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
    num_messages = df.shape[0]
    words = []
    for message in df['message']:
        words.extend(message.split())
    num_media_messages = df[df['message'] == '<Media omitted>\n'].shape[0]
    links = []
    for message in df['message']:
        links.extend(extract.find_urls(message))
    return num_messages, len(words), num_media_messages, len(links)

# ------------------ Busy Users ------------------

def most_busy_users(df):
    x = df['user'].value_counts().head()
    user_percent = round((df['user'].value_counts() / df.shape[0]) * 100, 2).reset_index().rename(
        columns={'index': 'name', 'user': 'percent'})
    return x, user_percent

# ------------------ Word Cloud ------------------

def create_wordcloud(selected_user, df):
    with open('stop_hinglish.txt', 'r', encoding='utf-8') as f:
        stop_words = f.read()

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    temp = df[df['user'] != 'group_notification']
    temp = temp[temp['message'] != '<Media omitted>\n']

    def remove_stop_words(message):
        return " ".join([
            word for word in message.lower().split()
            if word not in stop_words or emoji.is_emoji(word)
        ])

    temp['message'] = temp['message'].apply(remove_stop_words)

    wc = WordCloud(
        width=500,
        height=500,
        min_font_size=10,
        background_color='white',
        font_path=emoji_font_path if os.path.exists(emoji_font_path) else None
    )
    df_wc = wc.generate(temp['message'].str.cat(sep=" "))
    return df_wc

# ------------------ Most Common Words ------------------

def most_common_words(selected_user, df):
    with open('stop_hinglish.txt', 'r', encoding='utf-8') as f:
        stop_words = f.read()

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    temp = df[df['user'] != 'group_notification']
    temp = temp[temp['message'] != '<Media omitted>\n']

    words = []
    for message in temp['message']:
        for word in message.lower().split():
            if word not in stop_words or emoji.is_emoji(word):
                words.append(word)

    most_common_df = pd.DataFrame(Counter(words).most_common(20))
    return most_common_df

# ------------------ Emoji Analysis ------------------

def emoji_helper(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
    emojis = []
    for message in df['message']:
        emojis.extend([c for c in message if c in emoji.EMOJI_DATA])
    emoji_df = pd.DataFrame(Counter(emojis).most_common(len(Counter(emojis))))
    return emoji_df

# ------------------ Timeline ------------------

def monthly_timeline(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
    timeline = df.groupby(['year', 'month_num', 'month']).count()['message'].reset_index()
    timeline['time'] = timeline.apply(lambda row: f"{row['month']}-{row['year']}", axis=1)
    return timeline

def daily_timeline(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
    daily_timeline = df.groupby('only_date').count()['message'].reset_index()
    return daily_timeline

# ------------------ Activity ------------------

def week_activity_map(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
    return df['day_name'].value_counts()

def month_activity_map(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
    return df['month'].value_counts()

def activity_heatmap(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
    if df.empty or 'day_name' not in df.columns or 'period' not in df.columns:
        return None
    user_heatmap = df.pivot_table(index='day_name', columns='period', values='message', aggfunc='count').fillna(0)
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    user_heatmap = user_heatmap.reindex(day_order)
    return user_heatmap

def plot_activity_heatmap(user_heatmap):
    if user_heatmap is None or user_heatmap.empty:
        st.warning("No activity found to display in heatmap.")
    else:
        fig, ax = plt.subplots(figsize=(12, 6))
        sns.heatmap(user_heatmap, cmap='YlGnBu', linewidths=0.5, linecolor='gray')
        plt.title('Weekly Activity Heatmap', fontsize=16)
        st.pyplot(fig)
