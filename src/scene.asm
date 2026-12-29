; The lower part of the title: three floors of the boilerworks, a different Stoker on his rounds on each. They walk here,
; not in guards.asm: no map is loaded yet. The top floor, with Jack and the hole, is in front.asm.
SCENELINES = 6*SPRH             ; six rows, without the blank line after each
WALK    = 112                   ; pixels from one end of a floor to the other
scArt   = ptr2
scCol   = tmp+2
; For each row three bytes, which the drawing pulls off the stack: his shape, his colours, and how to put him in place
; (HMP1 in the upper half, turns of the waiting loop in the lower)
scRow   = rowJump
scFrac  = rowJump+18            ; for each walker: fraction of a pixel,
scPhase = scFrac+3              ; and how far he is on his way there and back

; Carry set: draw. Carry clear: walk
        subroutine
Scene   bcs DrawScene
        jmp Walkers

DrawScene
        tsx
        stx saveS
        ldx #scRow-1
        txs
        ldx #0                  ; X counts the lines of the scene, Y those of the sprite
ScFloor pla
        sta scArt
        pla
        sta scCol
        pla
        sta HMP1
        and #$0F
        sta tmp
        ldy #0                  ; 73 when it comes from below
        sta WSYNC               ; the blank line. The background for the next one is set while it is black
        sty GRP1
        sty COLUPF              ; 6
        lda ScenePF1,x
        sta PF1
        lda ScenePF2,x
        sta PF2                 ; 20
        ldy tmp
ScWait  dey
        bne ScWait
        samepage ScWait
        sta RESP1               ; 25 + 5 for each turn. Y is 0 now
        sta WSYNC
        sta HMOVE
        lda (scArt),y
        sta GRP1                ; 11
        lda (scCol),y
        sta COLUP1
        lda SceneCol,x
        sta COLUPF              ; 26
        inx
        iny
.line   lda (scArt),y
        sta WSYNC
        sta GRP1
        lda (scCol),y
        sta COLUP1              ; 11
        lda SceneCol,x
        sta COLUPF              ; 18
        lda ScenePF1,x
        sta PF1                 ; 25
        lda ScenePF2,x
        sta PF2                 ; 32
        inx
        iny
        cpy #SPRH
        bne .line               ; 40
        cpx #SCENELINES
        bne ScFloor             ; 45
        samepage ScFloor
        jmp SceneDone
        if * > $F600
        echo "the scene's drawing code is too long:", *
        err
        endif
        ds $F600-*,$EA          ; the tables must not cross a page
        include "scene.inc"
SceneDone
        sta WSYNC
        lda #0
        sta GRP1
        sta PF1
        sta PF2
        ldx saveS
        txs
        rts

; Moves the three and works out what DrawScene needs. Above the picture, about 600 cycles
        subroutine
Walkers ldx ptr+1               ; not on the title: nothing to do
        bne .title
        rts
.title  bpl .walk
        ldx #5                  ; its first frame
        lda #0
.start  sta scFrac,x
        dex
        bpl .start
.walk   lda #>GuardArt
        sta scArt+1
        lda #>SceneTint
        sta scCol+1
        ldx #2
.walker lda scFrac,x
        clc
        adc SceneSpeed,x
        sta scFrac,x
        lda scPhase,x
        adc #0
        cmp #2*WALK
        bcc .on
        lda #0
.on     sta scPhase,x
        ldy SceneWho,x
        sty tmp+1
        ldy #0                  ; facing right
        cmp #WALK
        bcc .there
        eor #$FF                ; on the way back
        adc #2*WALK
        ldy #<(SceneTint+SPRH)
        cpx #0
        bne .noEmber
        sty tmp+1               ; the Hothead has found an ember
.noEmber
        ldy #22
.there  sta tmp                 ; how far from the left
        and #2
        beq .even
        tya
        clc
        adc #11
        tay
.even   tya
        clc
        adc #<GuardArt
        ldy SceneRow,x
        sta scRow,y
        lda tmp+1
        sta scRow+1,y
        lda tmp
        clc
        adc #16
        sty tmp
        ldy #$FF
        sec
.div    iny
        sbc #15
        bcs .div
        eor #7
        asl
        asl
        asl
        asl
        sty tmp+1
        ora tmp+1
        ldy tmp
        sta scRow+2,y
        lda #<SceneNone         ; nobody in the row of bricks under him: black, beside the picture
        sta scRow+3,y           ; (any shape will do)
        sta scRow+4,y
        lda #9
        sta scRow+5,y
        dex
        bpl .walker
        rts
SceneSpeed .byte 97,72,53       ; as in the game: 77 is the ordinary Stoker
SceneWho .byte <SceneTint,<(SceneTint+2*SPRH),<(SceneTint+3*SPRH)
SceneRow .byte 0,6,12
