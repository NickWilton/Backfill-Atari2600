; After the last level the boiler goes out: the title's floors go dark from the bottom up, and each Stoker stops, cold and grey,
; when the dark gets to him. Then the status bar says so in turn with the score. The scene itself is in front.asm and
; scene.asm; this is what changes in it, once a frame, after everybody has walked.
DARKSTART = SCENELINES+15       ; a second to look around first
DARKPACE  = 3                   ; frames between lines, less 1: 1, 3, 7...

        subroutine
Stage   lda ptr+1
        and #2
        beq .rts                ; the title
        lda #0
        sta ptr                 ; the last hole is closed for good
        ldx jackDead
        beq .on
        sta jackDead            ; the first frame. Zero, or the theme would be silent
        lda #DARKSTART
        sta dark
.on     lda frame
        and #DARKPACE
        bne .floors
        ldx dark
        beq .floors
        dec dark
.floors ldx #2
.floor  lda dark
        cmp StageLine,x
        bcc .cold
        bne .next
        lda #SND_CRUSH          ; he grinds to a halt
        sta SNDPOS-WP
        bne .next
.cold   lda #0                  ; without a fraction to add to he never gets to the next pixel
        sta scFrac,x
        ldy StageRow,x
        lda #<(SceneTint+3*SPRH)
        sta scRow+1,y
.next   dex
        bpl .floor
        ldx dark
        bne .rts
        lda frame               ; every two seconds, in a frame without sound
        and #127
        cmp #1
        bne .rts
        bit frame
        bmi .score
        lda PAGE+0
        ldx #59
.copy   txa
        lsr
        tay
        lda Message,y
        sta HUD-WP,x
        dex
        bpl .copy
.rts    rts
.score  lda #6                  ; BarColumn draws it again
        sta DIRTY-WP
        rts
StageRow  .byte 0,6,12
StageLine .byte 6,28,50         ; about the middle of each Stoker
