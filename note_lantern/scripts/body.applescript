-- Usage: osascript body.applescript <note id>
-- Prints the note's HTML body. A note fetched by id costs one request.
on run argv
	tell application "Notes"
		set theBody to body of note id (item 1 of argv)
	end tell
	return theBody
end run
