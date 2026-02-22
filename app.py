import streamlit as st
import preprocessor, helper
import matplotlib.pyplot as plt
import seaborn as sns
import re
from datetime import datetime
import matplotlib.font_manager as fm
import os

# Load Segoe UI Emoji font for proper emoji display
emoji_font_path = "C:/Windows/Fonts/seguiemj.ttf"
if os.path.exists(emoji_font_path):
    emoji_font = fm.FontProperties(fname=emoji_font_path)
    plt.rcParams['font.family'] = emoji_font.get_name()
else:
    emoji_font = None

st.sidebar.title("Whatsapp Chat Analyzer")

uploaded_file = st.sidebar.file_uploader("Choose a file")
if uploaded_file is not None:
    bytes_data = uploaded_file.getvalue()
    raw_data = bytes_data.decode("utf-8")

    # Process chat formatting
    message_pattern = re.compile(r"^(\d{2}/\d{2}/\d{2}),\s*(\d{1,2}:\d{2})\s*([apAP][mM])\s*-\s*")
    name_pattern = re.compile(r"^(\d{2}/\d{2}/\d{2},\s*\d{1,2}:\d{2}\s*[apAP][mM]\s*-\s*)([A-Za-z0-9\s]+):\s*")
    
    updated_lines = []
    for line in raw_data.splitlines():
        match = message_pattern.match(line)
        if match:
            date_part = match.group(1)
            time_part = match.group(2)
            am_pm = match.group(3).upper()
            original_str = f"{date_part} {time_part}{am_pm}"
            try:
                dt_obj = datetime.strptime(original_str, "%d/%m/%y %I:%M%p")
                new_timestamp = dt_obj.strftime("%d/%m/%Y, %H:%M")
                new_line = message_pattern.sub(f"{new_timestamp} - ", line)

                name_match = name_pattern.match(new_line)
                if name_match:
                    name = name_match.group(2).strip()
                    name_with_underscore = name.replace(" ", "_")
                    new_line = new_line.replace(name, name_with_underscore)

                updated_lines.append(new_line)
            except:
                updated_lines.append(line)
        else:
            updated_lines.append(line)

    formatted_data = "\n".join(updated_lines)
    df = preprocessor.preprocess(formatted_data)

    user_list = df['user'].unique().tolist()
    if 'group_notification' in user_list:
        user_list.remove('group_notification')
    user_list.sort()
    user_list.insert(0, "Overall")

    selected_user = st.sidebar.selectbox("Show analysis wrt", user_list)

    if st.sidebar.button("Show Analysis"):

        # --- Stats Section ---
        num_messages, words, num_media_messages, num_links = helper.fetch_stats(selected_user, df)
        st.title("Top Statistics")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Messages", num_messages)
        col2.metric("Total Words", words)
        col3.metric("Media Shared", num_media_messages)
        col4.metric("Links Shared", num_links)

        # --- Monthly Timeline ---
        st.title("Monthly Timeline")
        timeline = helper.monthly_timeline(selected_user, df)
        fig, ax = plt.subplots()
        ax.plot(timeline['time'], timeline['message'], color='green')
        plt.xticks(rotation='vertical')
        st.pyplot(fig)

        # --- Daily Timeline ---
        st.title("Daily Timeline")
        daily_timeline = helper.daily_timeline(selected_user, df)
        fig, ax = plt.subplots()
        ax.plot(daily_timeline['only_date'], daily_timeline['message'], color='black')
        plt.xticks(rotation='vertical')
        st.pyplot(fig)

        # --- Activity Maps ---
        st.title('Activity Map')
        col1, col2 = st.columns(2)

        with col1:
            st.header("Most busy day")
            busy_day = helper.week_activity_map(selected_user, df)
            fig, ax = plt.subplots()
            ax.bar(busy_day.index, busy_day.values, color='purple')
            plt.xticks(rotation='vertical')
            st.pyplot(fig)

        with col2:
            st.header("Most busy month")
            busy_month = helper.month_activity_map(selected_user, df)
            fig, ax = plt.subplots()
            ax.bar(busy_month.index, busy_month.values, color='orange')
            plt.xticks(rotation='vertical')
            st.pyplot(fig)

        # --- Heatmap ---
        st.title("Weekly Activity Map")
        user_heatmap = helper.activity_heatmap(selected_user, df)
        if user_heatmap is not None:
            fig, ax = plt.subplots()
            sns.heatmap(user_heatmap, ax=ax)
            st.pyplot(fig)

        # --- Most Busy Users ---
        if selected_user == 'Overall':
            st.title('Most Busy Users')
            x, new_df = helper.most_busy_users(df)
            col1, col2 = st.columns(2)
            with col1:
                fig, ax = plt.subplots()
                ax.bar(x.index, x.values, color='red')
                plt.xticks(rotation='vertical')
                st.pyplot(fig)
            with col2:
                st.dataframe(new_df)

        # --- Wordcloud ---
        st.title("Wordcloud")
        df_wc = helper.create_wordcloud(selected_user, df)
        fig, ax = plt.subplots()
        ax.imshow(df_wc)
        ax.axis("off")
        st.pyplot(fig)

        # --- Most Common Words ---
        st.title("Most Common Words")
        most_common_df = helper.most_common_words(selected_user, df)
        fig, ax = plt.subplots()
        bars = ax.barh(most_common_df[0], most_common_df[1], color='skyblue')
        if emoji_font:
            ax.set_yticklabels(most_common_df[0], fontproperties=emoji_font)
        st.pyplot(fig)

        # --- Emoji Analysis ---
        st.title("Emoji Analysis")
        emoji_df = helper.emoji_helper(selected_user, df)
        col1, col2 = st.columns(2)
        with col1:
            st.dataframe(emoji_df)
        with col2:
            fig, ax = plt.subplots()
            ax.pie(emoji_df[1].head(), labels=emoji_df[0].head(), autopct="%0.2f")
            st.pyplot(fig)
