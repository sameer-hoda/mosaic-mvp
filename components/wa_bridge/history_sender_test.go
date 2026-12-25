package main

import (
	"testing"

	waProto "go.mau.fi/whatsmeow/binary/proto"
)

func strptr(s string) *string { return &s }

func TestResolveHistorySender(t *testing.T) {
	cases := []struct {
		name        string
		participant *string
		isFromMe    bool
		ownUser     string
		want        string
	}{
		{"pn participant normalizes to user",
			strptr("919999999999@s.whatsapp.net"), false, "911111111111", "919999999999"},
		{"lid participant normalizes to user",
			strptr("12345@lid"), false, "911111111111", "12345"},
		{"missing participant from me uses owner",
			nil, true, "911111111111", "911111111111"},
		{"missing participant not from me is unknown, never the chat",
			nil, false, "911111111111", ""},
		{"empty participant from me uses owner",
			strptr(""), true, "911111111111", "911111111111"},
		{"empty participant not from me is unknown",
			strptr(""), false, "911111111111", ""},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			if got := resolveHistorySender(tc.participant, tc.isFromMe, tc.ownUser); got != tc.want {
				t.Fatalf("got %q, want %q", got, tc.want)
			}
		})
	}
}

func TestExtractTextContentIncludesCaptions(t *testing.T) {
	if got := extractTextContent(nil); got != "" {
		t.Fatalf("nil message: got %q", got)
	}
	img := &waProto.Message{ImageMessage: &waProto.ImageMessage{Caption: strptr("site photo, crack near beam")}}
	if got := extractTextContent(img); got != "site photo, crack near beam" {
		t.Fatalf("image caption: got %q", got)
	}
	vid := &waProto.Message{VideoMessage: &waProto.VideoMessage{Caption: strptr("walkthrough part 2")}}
	if got := extractTextContent(vid); got != "walkthrough part 2" {
		t.Fatalf("video caption: got %q", got)
	}
	plain := &waProto.Message{Conversation: strptr("hello")}
	if got := extractTextContent(plain); got != "hello" {
		t.Fatalf("conversation: got %q", got)
	}
}
