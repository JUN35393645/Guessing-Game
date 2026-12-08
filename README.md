# Property Price Guessing Game

This Python web app compares pasted Facebook comments against the actual price
for three rounds. It ranks guesses by closeness, then by submission time. The
answer name comes from the comment beside the price, rather than the Facebook
profile name.

The app does not connect to Facebook or save the pasted comments to a database.
When hosted online, the text is sent to the hosting provider so the app can
process it.

## Run locally on Windows

Open PowerShell and run these commands once to install the dependencies:

```powershell
& 'C:\Users\hp\miniconda3\python.exe' -m pip install -r 'C:\Users\hp\OneDrive\Desktop\requirements.txt'
```

Then start the app:

```powershell
& 'C:\Users\hp\miniconda3\python.exe' 'C:\Users\hp\OneDrive\Desktop\Guessing Game.py'
```

Open <http://127.0.0.1:8000> in your browser. To stop the app, press **Ctrl+C**
in PowerShell.

## Deploy to Vercel (beginner guide)

Vercel needs a GitHub repository for this project. Upload only these files;
do not upload your whole Desktop:

- `app.py`
- `game_logic.py`
- `requirements.txt`
- `.python-version`

You may also upload this `README.md`. `Guessing Game.py` is only a local
launcher and is not needed for Vercel.

1. This is for a property company, so check Vercel's [plan terms](https://vercel.com/legal/terms#hobby-plan)
   before deploying: Vercel says the free Hobby plan is for personal or
   non-commercial use. Use a plan that permits your company's use (currently
   Pro), and confirm its price at [Vercel Pricing](https://vercel.com/pricing).
2. Sign in to [GitHub](https://github.com/) and create a new repository. Give
   it a name such as `property-guessing-game`. Choose **Private** if available
   for your GitHub account. Leave **Add a README file** unchecked.
3. On the new, empty repository page, choose **Add file**, then **Upload files**.
4. In File Explorer, open the folder that contains these project files. Select
   `app.py`, `game_logic.py`, `requirements.txt`, and `.python-version`, then
   drag them onto GitHub's upload page. The `.python-version` file may be
   hidden: in File Explorer, choose **View → Show → Hidden items** if needed.
5. On GitHub, scroll down and choose **Commit changes** to save the uploaded
   files to the repository.
6. Sign in to [Vercel](https://vercel.com/) and choose **Add New → Project**.
   Connect your GitHub account if asked.
7. Find the `property-guessing-game` repository and choose **Import**.
8. On the configuration page, keep the default settings. Vercel should detect
   the Python app from `requirements.txt` and `app.py`. Do not enter a
   framework preset, build command, or output directory unless Vercel asks.
9. Choose **Deploy** and wait for the deployment to finish. Choose **Visit** to
   open the game.
10. Test the three rounds and the **Next ranked answer** button using sample
   comments before sharing the URL.

If GitHub or Vercel reports an error, open the deployment's **Build Logs**,
copy the error text, and use it to troubleshoot. Do not share passwords or
access tokens.

The deployed URL does not have a sign-in screen. Anyone you share it with can
open and use the calculator, so share it only with the game hosts unless you
add access protection.

## Important limitations

The parser recognizes the Facebook timestamp/comment format in the example,
including copied feeds with missing line breaks. It ignores common labels like
`Reply` and `See translation`, but unusual layouts or unclear answers may be
skipped. Review the ranked list before announcing a winner.

Currency symbols are ignored when comparing amounts. Use the same currency for
the target price and all guesses in a round. Pasted comments are sent to Vercel
for processing; the app does not save them in a database. Confirm your
company's data-handling requirements before pasting real comments into a
hosted service.
