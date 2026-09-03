# Reddit Downloader

Download images and videos from your saved posts on reddit

## Usage

1. Install requirements using `pip install -r requirements.txt`
2. Go to https://www.reddit.com/prefs/apps and create a new app
3. Create `config.json` and input your credentials:

   ```json
   {
     "client_id": "your client id",
     "client_secret": "your client secret",
     "password": "your password",
     "user_agent": "your user agent",
     "username": "your username",
     "unsave": false
   }
   ```

> [!NOTE]  
> Setting `"unsave": true` will automatically unsave the post after downloading.

4. Run the program using `python3 main.py`

## Supported Image hosts

- Reddit
- Imgur
- RedGifs

## TODO

- Add v.redd.it support
- Add cross-post support
- Implement arguments, including error supression
- Implement better error handling (e.g. removed imgur images)

## Known Problems

- Cross-posts cause a www.reddit.com error
- requests.get errors when site is down
