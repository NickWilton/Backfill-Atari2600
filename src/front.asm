; Everything around the game itself: title, lives, score, switches, status bar text and what happens
; between levels. Tick runs once a frame, below the picture, before the guards think. Between runs when a level has to be
; loaded, draws its own frames, and leaves the game set up for the loader.

SOUNDTIME  = 10                 ; what the sound needs, in 64-cycle timer steps
TICKTIME   = 12                 ; and the longer of Tick's other two jobs
STARTLIVES = 3
MAXLIVES   = 9
PULSESLOW  = 23                 ; boiler pulse: events between beats, 15 events a second
PULSEFAST  = 4                  ; when a hole is about to close
THUDROWS   = 30                 ; lines fallen, less the first step or two: three rows
SOONTICKS  = 75                 ; that is, within 2.5 seconds
BLANKLINES = 170                ; above the status bar
TITLEREST  = 20                 ; the same, below the title's floors
TITLETOP   = 8                  ; and above and below the logo
TITLEGAP   = 9
DIGS       = 32                 ; on the title: the frames Jack digs for, and when the hole starts to close
CLOSES     = 176

; Which way Jack stands on the title -> Y: he digs, watches, and cheers when the bricks come back.
        subroutine
JackPose
        ldy #ART_STAND
        lda frame
        ldx ptr
        cpx #SPRH
        bcs .watch
        and #8
        beq .done
        ldy #ART_HANG
.done   rts
.watch  cmp #DIGS
        bcs .done
        ldy #JACK_DIG
        rts
        include "glyphs.inc"

        subroutine
.later  rts
Tick    lda INTIM
        bmi .later
        cmp #6                  ; the switches and Fall take up to four and a half steps
        bcc .later
        lda PAGE+3
        jsr Pressed
        beq .noSwitch
        lsr
        lda #RESTART
        bcs .leave
        lda #QUIT
.leave  sta jackDead            ; the main loop goes to Between
        bne .silent
.noSwitch
        lda hold                ; the colour switch pauses
        eor SWCHB
        eor #PAUSED
        and #PAUSED
        eor hold
        sta hold
        dec tmp                 ; (only to take as long as ever: the recorded solutions depend on it)
        and #PAUSED
        beq .running
.silent lda #0
        sta AUDV0
        sta AUDV1
        beq .done
.lights jmp FarLights
.running
        bit hold                ; a level starts with the first move
        bmi .lights
        bvc TickOn
        lda SWCHA
        and #$F0
        eor #$F0
        bne .begin
        bit INPT4
        bpl .begin
        lda frame               ; Jack waves, so that he is easy to find
        and #16
        beq .armsDown
        lda #ART_HANG-ART_STAND
.armsDown
        clc
        adc #ART_STAND
        sta jackArt
        bne TickOn
.begin  lda #ART_STAND
        sta jackArt
        lda hold
        and #$FF-WAITMOVE
        sta hold
TickOn  jsr Fall
        lda INTIM               ; no time: whatever was due waits for its next turn
        bmi .done
        cmp #SOUNDTIME
        bcc .done
        tax
        lda frame               ; sound every other frame, the rest every fourth
        lsr
        bcs .odd
        jsr FarSound
        jmp .done
.odd    cpx #TICKTIME
        bcc .done
        lsr
        bcs .bar
        jsr Events
        jmp .done
.bar    jsr BarColumn
.done   lda PAGE+0
.rts    rts

; A thud when Jack lands after a long fall
        subroutine
Fall    ldy jackArt             ; is he falling? Then his arms are up and he is lower than last drawn
        cpy #ART_HANG
        bne .landed
        lda oldJack
        cmp jackY
        bcs .caught
        lda FALLTOP
        bne .fell
        lda jackY
        sta FALLTOP-WP
        bne .fell
.landed lda FALLTOP
        beq .fell
        lda jackY
        sec
        sbc FALLTOP
        ldy #SND_THUD3
        cmp #THUDROWS+60
        bcs .thud
        ldy #SND_THUD2
        cmp #THUDROWS+24
        bcs .thud
        ldy #SND_THUD1
        cmp #THUDROWS
        bcc .caught
.thud   jsr Play
.caught lda #0                  ; also when he catches a rope
        sta FALLTOP-WP
.fell   rts

; A = switches that have just been pressed: bit 0 Reset, bit 1 Select. Z set if none.
Pressed lda SWCHB
        and #3
        tax
        eor #3
        and OLDSW
        stx OLDSW-WP
        rts

; Starts sound Y on voice 0 unless something more important is playing. Keeps X.
Play    tya
        cmp SNDPOS
        bcc .less
        sta SNDPOS-WP
        lda #0
        sta SNDLEFT-WP
.less   rts

; ---- what has happened since the last look: score and sounds ------------------
        subroutine
Events  lda embers
        cmp OLDEMB
        beq .noEmber
        sta OLDEMB-WP
        bcs .noEmber            ; more than before: a new level
        ldy #SND_EMBER
        tax
        bne .ember
        lda #FASTSTEPS
        sta TEMPO-WP
        ldy #SND_EXIT
.ember  jsr Play
        ldy #2
        ldx #5                  ; 25 points
        jsr AddScore
.noEmber
        ldx guards              ; only those there are: the others' variables hold what the screens of text left there
        bpl .next
.guard  lda guardState,x
        cmp OLDSTATE,x
        beq .next
        sta OLDSTATE-WP,x
        ldy #SND_TRAP
        cmp #G_TRAPPED
        beq .play
        cmp #G_GONE
        bne .next
        stx tmp
        ldy #0
        ldx #4                  ; 50 points
        jsr AddScore
        ldx tmp
        ldy #SND_CRUSH
.play   jsr Play
.next   dex
        bpl .guard
        ldy OLDDEAD
        lda jackDead
        sta OLDDEAD-WP
        beq .alive
        cpy #0
        bne .alive
        ldy #SND_CAUGHT
        jsr Play
.alive  ldy OLDDIG
        lda digTime
        sta OLDDIG-WP
        beq .noDig
        cpy #0
        bne .noDig
        ldy #SND_DIG
        jsr Play
.noDig  lda hold
        bne .rts
        lda jackY               ; a footstep every tile along, or 8 lines up or down
        lsr
        clc
        adc jackX
        and #$FC
        cmp OLDSTEP
        beq .noStep
        sta OLDSTEP-WP
        bit SWCHB
        bpl .noStep             ; no footsteps under the theme
        lda #SND_STEP
        bne .voice1
.noStep lda frame               ; look at one hole at a time
        lsr
        lsr
        and #15
        cmp #MAXHOLES
        bcs .noHole
        tax
        lda PAGE+0
        ldy HOLET,x
        lda PAGE+3
        tya
        beq .noHole
        cmp #SOONTICKS
        bcs .noHole
        lda #4                  ; beats
        sta SOON-WP
        lda PULSE
        cmp #PULSEFAST+1
        bcc .noHole
        lda #PULSEFAST
        sta PULSE-WP
.noHole ldx PULSE
        dex
        bpl .wait
        ldx #PULSESLOW
        ldy SOON
        beq .beat
        ldx #PULSEFAST
        dey
        sty SOON-WP
.beat   stx PULSE-WP
        lda #SND_PULSE
        bit SWCHB
        bmi .voice1
        ldy SOON                ; with the theme, only the warning is heard
        beq .rts
        ldy #SND_TICK
        jmp Play
.voice1 ldx SNDPOS+1
        bne .rts
        sta SNDPOS+1-WP
.rts    rts
.wait   stx PULSE-WP
        rts

; Adds 5 to digit X of the score (5 is the last one) and Y to the one before it, and carries. The first digit goes on with letters
; after the 9. Stops at T9999
        subroutine
AddScore
        lda #5
        clc
.digit  adc TEXT+3,x
        cmp #10
        bcc .fits
        cpx #1
        beq .first
        sbc #10                 ; (carry is set, and stays set)
.fits   sta TEXT+3-WP,x
        tya
        ldy #0
        dex
        bne .digit
        beq .redraw
.first  cmp #CH_TOP+1
        bcc .fits
        lda #9
        ldx #4
.nines  sta TEXT+4-WP,x
        dex
        bne .nines
.redraw lda #6
        sta DIRTY-WP
        rts

; ---- status bar ----------------------------------------------------------------
; Draws one of its six columns, two characters, if any are out of date
        subroutine
BarColumn
        ldx DIRTY
        beq .rts
        dex
        stx DIRTY-WP
        txa
        asl
        sta tmp+2
        tay
        lda TEXT,y              ; five bytes each
        asl
        asl
        adc TEXT,y
        sta tmp
        lda TEXT+1,y
        asl
        asl
        adc TEXT+1,y
        sta tmp+1
        tya
        asl
        asl
        adc tmp+2               ; column * 10 (carry is clear)
        tay
        lda #5
        sta tmp+3
        lda PAGE+0
.row    ldx tmp+1
        lda GlyphL,x
        lsr
        lsr
        lsr
        lsr
        ldx tmp
        ora GlyphL,x
        sta HUD-WP,y
        iny
        sta HUD-WP,y
        iny
        inc tmp
        inc tmp+1
        dec tmp+3
        bne .row
        lda PAGE+3
.rts    rts

; Shows level X (0 = the first) and draws the whole bar. About 2000 cycles.
        subroutine
ShowLevel
        inx
        txa
        ldx #0
.tens   cmp #10
        bcc .ones
        sbc #10
        inx
        bne .tens
.ones   sta TEXT+2-WP
        stx TEXT+1-WP
WholeBar
        ldx #6
        stx DIRTY-WP
.column jsr BarColumn
        lda DIRTY
        bne .column
        rts

; ---- between levels --------------------------------------------------------------
        subroutine
Between lda PAGE+3
        lda #0
        sta hold
        sta SNDPOS-WP
        sta SNDPOS+1-WP
        lda #STEPFRAMES
        sta TEMPO-WP
        ldx jackDead
        cpx #LEVELOVER
        beq .died
        cpx #FINISHED
        beq .finished
        cpx #RESTART
        beq .again
        lda SWCHB               ; Reset on the screen after the last life: the same first level again, as during the game
        lsr
        bcc .again
.title  jmp Title               ; power-on, or Select
.again  jsr FarBest
        jmp NewGame

.died   ldx TEXT+11
        dex
        stx TEXT+11-WP
        bne PlayLevel
        ldy #SND_OVER           ; the last one. First the screen that says how far he got (text.asm), then the title
        jsr Play
        jsr FarBest
        lda #QUIT
        sta jackDead
        sta LIGHT-WP
        sta fireOld             ; if he is still digging: that is no reason to start a new game
        rts

.finished
        ldy #2
        ldx #4                  ; 250 points
        jsr AddScore
        ldy #SND_CLEAR
        jsr Interlude
        ldx LEVEL
        inx
        cpx #LEVELS
        bcc .level
        lda #0
        jsr SetPlace
.ending lda #2                  ; see ending.asm
        jsr Show
        jsr Pressed
        lsr
        bcs .again
        bne .title
        lda dark                ; not before the scene is over
        bne .ending
        ldx INPT4
        bmi .ending
        lda #$80                ; this press is used up: Jack mustn't dig
        sta fireOld
        lda #LIGHTUP
        sta LIGHT-WP
        ldx LOOPS               ; only now: whoever gives up in the ending got to the last level
        cpx #ROUNDS-1
        bcs .most
        inx
        stx LOOPS-WP
.most
        ldx #0
.level  stx LEVEL-WP
        txa
        and #3
        bne PlayLevel
        ldx TEXT+11             ; every fourth level: another life
        cpx #MAXLIVES
        bcs PlayLevel
        inx
        stx TEXT+11-WP

PlayLevel
        lda #0
        jsr Show                ; a whole frame's spare time for what follows
        lda LOOPS               ; the letter of the round
        clc
        adc #CH_L
        sta TEXT-WP
        ldx LEVEL
        jsr ShowLevel
        lda LEVEL               ; the two places take turns every four levels
        and #4
        jsr SetPlace
        lda SWCHB               ; how fast are the guards? With the left difficulty switch on A as fast as in the next round
        asl
        asl                     ; the switch -> carry
        lda LOOPS
        adc #0
        tax
        lda RunSpeeds,x
        sta GRUN-WP
        asl                     ; and up or down: 230, 240, 250, then 255
        adc #76
        bcc .climb
        lda #255
.climb  sta GCLIMB-WP
        ldx #FALLTOP-OLDSTATE
        lda #0
.clear  sta OLDSTATE-WP,x
        dex
        bpl .clear
        lda #PULSESLOW
        sta PULSE-WP
        bit SWCHB               ; the theme's opening is the starting tune
        bpl .theme
        lda #SND_START
        sta SNDPOS-WP
        lda #SND_START2
        sta SNDPOS+1-WP
.theme  rts

; Pixels a frame, in 256ths, for each round, and once more for the switch in the last one. Jack does 103: they do 75, 80, 84, 88, 92, 96,
; 100 and 104% of that (Nick). Climbing is worked out from it, in 256ths of a scanline a frame
RunSpeeds   .byte 77,82,87,91,95,99,103,107,107

; Goes to the boilerworks (A = 0) or the Gasworks (4). In a new place its own tune starts from the top, on the next beat
        subroutine
SetPlace
        asl
        asl
        asl
        asl
        cmp PLACE
        beq .rts
        sta PLACE-WP
        ora #16                 ; the last step of the second half: the first one comes next
        sta HALF-WP
        lda #$FF
        sta STEPNO-WP
        lda #0                  ; forget the note that was looked up
        sta READY-WP
.rts    rts

; Plays tune Y over a black screen with the status bar
        subroutine
Interlude
        jsr Play
.frame  lda #0
        jsr Show
        lda SNDPOS
        bne .frame
        rts

        subroutine
Title   jsr FarBest
        jsr Keep                ; the last game, to show it in turn with the best
        ifconst FIRSTLEVEL
        lda #FIRSTLEVEL-1
        sta START-WP
        lda #0
        else
        lda #0                  ; unless Select says otherwise, the next one starts on level 1
        sta START-WP
        endif                   ; and the title and the ending are in the boilerworks
        jsr SetPlace
        lda #$80                ; the first frame of the title: everybody starts at the left
        sta TITLE-WP
        jsr Show
        jmp .last
.wait   lda frame               ; about two seconds each
        sec
        sbc TURNED
        and #127
        bne .show
        lda TEXT+10
        cmp #CH_X
        bcc .last               ; H
        bne .show               ; a space: Select has been pressed, and only its level is on show
        ldy #BEST-LAST+7
        ldx #7
        jsr PutX
        ldx #CH_H               ; HI
        stx TEXT+10-WP
        ldx #CH_I
        stx TEXT+11-WP
        jsr WholeBar            ; at once, so that nobody sees half of each
        beq .show
.last   ldy #10
        ldx #10
        jsr PutX
        jsr WholeBar
        lda frame
        sta TURNED-WP
.show   lda #1
        jsr Show
        lda INPT4               ; Fire pressed just now?
        eor #$FF
        and #$80
        tax
        eor fireOld
        stx fireOld
        and fireOld
        sta tmp
        jsr Pressed
        lsr
        bcs NewGame
        bne .select
        lda tmp
        beq .wait
NewGame lda #0
        sta TITLE-WP
        sta LOOPS-WP
        ldx #4
.score  sta TEXT+4-WP,x
        dex
        bpl .score
        lda #STARTLIVES
        sta TEXT+11-WP
        lda #CH_X
        sta TEXT+10-WP
        lda #CH_SPACE
        sta TEXT+3-WP
        lda START
        sta LEVEL-WP
        lda #LIGHTUP            ; before the first level: a few words about where he is, and the lights come on (crossing.asm)
        sta LIGHT-WP
        jmp PlayLevel
.select lda START
        clc
        adc #4
        cmp #LEVELS
        bcc .set
        lda #0
.set    sta START-WP
        ldx #8
        lda #CH_L               ; whoever chooses a level begins in the first round
        sta TEXT-WP
        lda #CH_SPACE
.blank  sta TEXT+3-WP,x
        dex
        bpl .blank
        ldx START
        jsr ShowLevel
        beq .show

; Shows X+1 characters, the last of them from LAST+Y, on the status bar from its second one on. The fourth is the first
        subroutine
PutX
.char   bit PAGE+0
        lda LAST,y
        bit PAGE+3
        sta TEXT+1-WP,x
        dey
        dex
        bpl .char
        lda TEXT+3
        sta TEXT-WP
        lda #CH_SPACE
        sta TEXT+3-WP
        rts

; One whole frame, in step with the game's own: A = 1 the title ($80 its first frame), 2 the ending, 0 only the status bar.
; Returns below the picture with BOTTIME to spare.
        subroutine
Show    sta ptr+1
.last   lda INTIM
        bne .last
        lda #2
        sta WSYNC
        sta VSYNC
        sta WSYNC
        sta WSYNC
        lda #0
        sta WSYNC
        sta VSYNC
        lda #TOPTIME
        sta TIM64T
        inc frame
        lda frame
        lsr
        bcs .odd
        jsr FarSound
        jmp .walk
.odd    jsr BarColumn
.walk   clc
        jsr FarScene            ; the title's other Stokers walk on
        lda PAGE+0
.top    lda INTIM
        bne .top
        sta WSYNC
        sta VBLANK
        ldx #BLANKLINES
        lda ptr+1
        beq .bar
        jsr DrawTitle
        ldx #TITLEREST
.bar    sta WSYNC
        dex
        bne .bar
        jsr DrawBar
        lda #2
        sta VBLANK
        lda #BOTTIME
        sta TIM64T
        lda PAGE+3
        rts

        subroutine
DrawTitle
        ldx #TITLETOP
.above  sta WSYNC
        dex
        bne .above
        jsr DrawLogo
        jsr JackPose
        lda PAGE+3              ; the sprite shapes
        sta WSYNC
        sta HMCLR
        lda #$F0
        sta HMP0
        lda #$10
        sta HMP1                ; 13
        ldx #5                  ; 15
.wait   dex
        bne .wait               ; 39
        nop                     ; 41
        sta RESP0               ; 44: Jack, left of the hole in the middle
        sta RESP1               ; 47: the Stoker in it
        sta WSYNC
        sta HMOVE
        ldx #TITLEGAP
.gap    sta WSYNC
        dex
        bne .gap
.jack   sta WSYNC
        lda JackArt,y
        sta GRP0
        lda JackCol,x
        sta COLUP0
        iny
        inx
        cpx #SPRH
        bne .jack
        sta WSYNC
        ldx #0
        stx GRP0
        ldy #22                 ; the Stoker looks at Jack and struggles
        lda frame
        and #16
        beq .hole
        ldy #33
.hole   sta WSYNC
        lda TopCol,x
        sta COLUPF              ; 7
        lda TopPF1,x
        sta PF1                 ; 14
        lda TopPF2,x
        cpx ptr                 ; the bricks close over him from below
        bcs .full
        and #$7F
.full   sta PF2                 ; 28
        lda GuardCol,x
        sta COLUP1              ; 35
        lda #0
        bcs .hide
        lda GuardArt,y
.hide   sta GRP1                ; 46
        iny
        inx
        cpx #SPRH
        bne .hole
        sta WSYNC
        lda #0
        sta COLUPF
        sta GRP1
        sec
        jsr FarScene            ; the floors below
        lda PAGE+0
        rts
