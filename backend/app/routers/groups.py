from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.group_member import GroupMember
from app.models.group import Group
from app.models.user import User
from app.schemas.group_schema import GroupCreate,MemberResponse, GroupResponse, DeleteGroupRequest, LeaveGroupRequest, JoinGroupRequest
from datetime import datetime
from app.dependencies import get_current_user, AuthenticatedUser

router = APIRouter(prefix="/groups", tags=["Groups"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=GroupResponse)
def create_group(
    group: GroupCreate,
    db: Session = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    if current_user.id is None:
        raise HTTPException(status_code=401, detail="Authentication required")
    admin_id = current_user.id
    # validate admin user
    admin = db.query(User).filter(User.id == admin_id).first()
    if not admin:
        raise HTTPException(status_code=404, detail="Admin user not found")

    new_group = Group(
        name=group.name,
        admin_id=admin_id,
        created_at=datetime.utcnow()
    )
    db.add(new_group)
    db.commit()
    db.refresh(new_group)

    admin_member = GroupMember(group_id=new_group.id, user_id=admin_id, role="admin")
    db.add(admin_member)
    db.commit()

    # return with admin_username
    return {
        "id": new_group.id,
        "name": new_group.name,
        "admin_id": new_group.admin_id,
        "admin_username": admin.username,
        "created_at": new_group.created_at
    }


@router.post("/join")
def join_group(
    request: JoinGroupRequest,
    db: Session = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    if current_user.id is None:
        raise HTTPException(status_code=401, detail="Authentication required")
    user_id = current_user.id
    # check kama group ipo
    group = db.query(Group).filter(Group.id == request.group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    # check kama user yupo
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # check kama tayari ni member
    existing = db.query(GroupMember).filter(
        GroupMember.group_id == request.group_id,
        GroupMember.user_id == user_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Already a member")

    # add membership
    member = GroupMember(group_id=request.group_id, user_id=user_id)
    db.add(member)
    db.commit()
    db.refresh(member)

    return {"status": "success", "message": f"{user.username} joined {group.name}"}

@router.post("/leave")
def leave_group(
    request: LeaveGroupRequest,
    db: Session = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    if current_user.id is None:
        raise HTTPException(status_code=401, detail="Authentication required")
    user_id = current_user.id
    # check kama group ipo
    group = db.query(Group).filter(Group.id == request.group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    # check kama user yupo
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # check kama user ni member
    membership = db.query(GroupMember).filter(
        GroupMember.group_id == request.group_id,
        GroupMember.user_id == user_id
    ).first()
    if not membership:
        raise HTTPException(status_code=400, detail="User is not a member of this group")

    # kama ni admin
    if membership.role == "admin":
        # hesabu admins wote
        admins = db.query(GroupMember).filter(
            GroupMember.group_id == request.group_id,
            GroupMember.role == "admin"
        ).all()

        if len(admins) <= 1:
            raise HTTPException(
                status_code=400,
                detail="Group must have at least one admin. Transfer admin role before leaving."
            )

    # remove membership
    db.delete(membership)
    db.commit()

    return {"status": "success", "message": f"{user.username} left {group.name}"}


@router.post("/delete")
def delete_group(
    request: DeleteGroupRequest,
    db: Session = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    if current_user.id is None:
        raise HTTPException(status_code=401, detail="Authentication required")
    admin_id = current_user.id
    group = db.query(Group).filter(Group.id == request.group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    if group.admin_id != admin_id:
        raise HTTPException(status_code=403, detail="Only admin can delete group")

    members = db.query(GroupMember).filter(GroupMember.group_id == request.group_id).all()
    member_count = len(members)

    # case 1: only admin is member
    if member_count == 1:
        db.delete(group)
        db.commit()
        return {"status": "success", "message": f"Group '{group.name}' deleted by admin"}

    # case 2: admin wants to remove all members then delete
    if request.remove_all_members:
        for m in members:
            if m.user_id != admin_id:
                db.delete(m)
        db.delete(group)
        db.commit()
        return {"status": "success", "message": f"Group '{group.name}' deleted after removing all members"}

    # case 3: admin wants to transfer ownership
    if request.transfer_to_user_id:
        new_admin = db.query(User).filter(User.id == request.transfer_to_user_id).first()
        if not new_admin:
            raise HTTPException(status_code=404, detail="New admin user not found")

        # check kama new_admin ni member wa group
        member = db.query(GroupMember).filter(
            GroupMember.group_id == request.group_id,
            GroupMember.user_id == new_admin.id
        ).first()
        if not member:
            raise HTTPException(status_code=400, detail="New admin must be a group member")

        group.admin_id = new_admin.id
        db.commit()
        return {"status": "success", "message": f"Admin transferred group '{group.name}' to {new_admin.username}"}

    raise HTTPException(status_code=400, detail="Invalid delete request")

@router.post("/{group_id}/remove_member")
def remove_member(
    group_id: int,
    member_id: int,
    db: Session = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    if current_user.id is None:
        raise HTTPException(status_code=401, detail="Authentication required")
    admin_id = current_user.id
    group = db.query(Group).filter(Group.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    if group.admin_id != admin_id:
        raise HTTPException(status_code=403, detail="Only admin can remove members")

    member = db.query(GroupMember).filter(GroupMember.group_id == group_id, GroupMember.user_id == member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found in group")

    db.delete(member)
    db.commit()
    return {"status": "success", "message": f"Member {member_id} removed from group '{group.name}'"}


@router.post("/{group_id}/assign_admin")
def assign_admin(
    group_id: int,
    new_admin_id: int,
    db: Session = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    if current_user.id is None:
        raise HTTPException(status_code=401, detail="Authentication required")
    admin_id = current_user.id
    group = db.query(Group).filter(Group.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    if group.admin_id != admin_id:
        raise HTTPException(status_code=403, detail="Only current admin can assign new admin")

    member = db.query(GroupMember).filter(GroupMember.group_id == group_id, GroupMember.user_id == new_admin_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="New admin must be a group member")

    group.admin_id = new_admin_id
    member.role = "admin"
    db.commit()
    return {"status": "success", "message": f"New admin {new_admin_id} assigned for group '{group.name}'"}


@router.get("/", response_model=list[GroupResponse])
def get_groups(
    db: Session = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    if current_user.id is None:
        raise HTTPException(status_code=401, detail="Authentication required")
    groups = db.query(Group).all()
    response = []

    for g in groups:
        membership = db.query(GroupMember).filter(
            GroupMember.group_id == g.id,
            GroupMember.user_id == current_user.id,
        ).first()
        if not membership and g.admin_id != current_user.id:
            continue
        # admin info
        admin = db.query(User).filter(User.id == g.admin_id).first()

        # members info
        members = db.query(GroupMember).filter(GroupMember.group_id == g.id).all()
        member_list = []
        for m in members:
            u = db.query(User).filter(User.id == m.user_id).first()
            if u:
                member_list.append({
                    "id": u.id,
                    "username": u.username
                })

        response.append({
            "id": g.id,
            "name": g.name,
            "admin_id": g.admin_id,
            "admin_username": admin.username if admin else "Unknown",
            "members": member_list,
            "created_at": g.created_at if hasattr(g, "created_at") else datetime.utcnow()
        })
    return response

@router.get("/{group_id}", response_model=GroupResponse)
def get_group(
    group_id: int,
    db: Session = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    if current_user.id is None:
        raise HTTPException(status_code=401, detail="Authentication required")
    group = db.query(Group).filter(Group.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")
    membership = db.query(GroupMember).filter(
        GroupMember.group_id == group_id,
        GroupMember.user_id == current_user.id,
    ).first()
    if not membership and group.admin_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not a member of this group")

    # admin info
    admin = db.query(User).filter(User.id == group.admin_id).first()

    # members info
    members = db.query(GroupMember).filter(GroupMember.group_id == group.id).all()
    member_list = []
    for m in members:
        u = db.query(User).filter(User.id == m.user_id).first()
        if u:
            member_list.append(MemberResponse(id=u.id, username=u.username))

    return GroupResponse(
        id=group.id,
        name=group.name,
        admin_id=group.admin_id,
        admin_username=admin.username if admin else "Unknown",
        members=member_list,
        created_at=group.created_at
    )


